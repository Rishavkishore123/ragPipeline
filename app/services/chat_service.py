
from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.rag.retrieval import retrieve_chunks

from app.services.llm_service import (
    generate_answer,
    extract_task_intent
)

from app.services.conversation_service import (
    create_conversation,
    get_conversation,
    save_message,
    get_conversation_history
)

from app.services.task_query_service import get_tasks_for_user

from app.core.permissions import get_accessible_projects

from app.models import (
    User,
    Project,
    ProjectMembership,
    ActionPreview
)


# --------------------------------------------------
# TASK CREATION INTENT
# --------------------------------------------------

def looks_like_task_request(question: str) -> bool:
    question_lower = question.lower()

    task_phrases = [
        "create a task",
        "create task",
        "add a task",
        "make a task",
        "prepare a task",
        "assign a task",
        "assign task",
        "create a follow-up",
        "create follow up",
        "add a follow-up",
        "add follow up",
        "make this a task",
        "turn this into a task"
    ]

    return any(
        phrase in question_lower
        for phrase in task_phrases
    )


def normalize_name(value: str) -> str:
    return " ".join(value.strip().lower().split())


def prepare_task_preview(
    intent_data: dict,
    user: User,
    db: Session
):
    """
    Validate extracted task details and create a pending preview.
    This function does not create the actual Task.
    """

    if intent_data.get("needs_clarification"):
        return {
            "type": "clarification",
            "answer": (
                intent_data.get("clarification_question")
                or "Could you provide more details about the task?"
            ),
            "task_preview": None
        }

    project_name = intent_data.get("project_name")

    if not isinstance(project_name, str) or not project_name.strip():
        return {
            "type": "clarification",
            "answer": "Which project should this task belong to?",
            "task_preview": None
        }

    projects = db.query(Project).all()

    matching_projects = [
        project
        for project in projects
        if normalize_name(project.name) == normalize_name(project_name)
    ]

    if len(matching_projects) != 1:
        return {
            "type": "clarification",
            "answer": (
                "I couldn't identify that project. "
                "Please provide the exact project name."
            ),
            "task_preview": None
        }

    project = matching_projects[0]

    if project.status != "active":
        return {
            "type": "clarification",
            "answer": (
                f"The project '{project.name}' is not active. "
                "Please select an active project."
            ),
            "task_preview": None
        }

    title = intent_data.get("title")

    if not isinstance(title, str) or len(title.strip()) < 3:
        return {
            "type": "clarification",
            "answer": "Please provide a clear task title.",
            "task_preview": None
        }

    title = title.strip()

    if len(title) > 200:
        return {
            "type": "clarification",
            "answer": "The task title must be 200 characters or fewer.",
            "task_preview": None
        }

    description = intent_data.get("description")

    if description is not None and not isinstance(description, str):
        return {
            "type": "clarification",
            "answer": "Please provide a valid task description.",
            "task_preview": None
        }

    assigned_to = None
    assignee_email = intent_data.get("assignee_email")

    if assignee_email:
        if not isinstance(assignee_email, str):
            return {
                "type": "clarification",
                "answer": "Please provide a valid employee email address.",
                "task_preview": None
            }

        employee = db.query(User).filter(
            func.lower(User.email) == assignee_email.strip().lower(),
            User.is_active == True,
            User.organization_id == project.organization_id,
            User.role == "employee"
        ).first()

        if employee is None:
            return {
                "type": "clarification",
                "answer": (
                    "I couldn't find an active employee with that email "
                    "in this project's organization."
                ),
                "task_preview": None
            }

        membership = db.query(ProjectMembership).filter(
            ProjectMembership.user_id == employee.id,
            ProjectMembership.project_id == project.id
        ).first()

        if membership is None:
            return {
                "type": "clarification",
                "answer": (
                    f"{employee.email} is not a member of "
                    f"the {project.name} project."
                ),
                "task_preview": None
            }

        assigned_to = employee.id

    now = datetime.now(timezone.utc)

    preview = ActionPreview(
        created_by=user.id,
        organization_id=project.organization_id,
        project_id=project.id,
        assigned_to=assigned_to,
        title=title,
        description=description,
        status="pending",
        created_at=now,
        expires_at=now + timedelta(minutes=15)
    )

    try:
        db.add(preview)
        db.commit()
        db.refresh(preview)

    except Exception:
        db.rollback()
        raise

    preview_data = {
        "id": preview.id,
        "project_id": project.id,
        "project_name": project.name,
        "assigned_to": assigned_to,
        "assignee_email": assignee_email,
        "title": preview.title,
        "description": preview.description,
        "status": preview.status,
        "expires_at": preview.expires_at
    }

    return {
        "type": "action_preview",
        "answer": (
            "I've prepared a task preview. "
            "Please review it carefully and confirm it using "
            f"POST /action-previews/{preview.id}/confirm. "
            "No task has been created yet."
        ),
        "task_preview": preview_data
    }


# --------------------------------------------------
# TASK QUESTION DETECTION
# --------------------------------------------------

def detect_task_question(
    question: str,
    user: User,
    db: Session
):
    """
    Identify simple task-related questions and their filters.
    Project access is checked against the authenticated user.
    """

    question_lower = question.lower()

    task_keywords = [
        "task",
        "tasks",
        "overdue",
        "pending task",
        "completed task"
    ]

    if not any(word in question_lower for word in task_keywords):
        return None

    accessible_projects = get_accessible_projects(user, db)
    all_projects = db.query(Project).all()

    accessible_project_names = {
        normalize_name(project.name): project.name
        for project in accessible_projects
    }

    # Identify whether the question mentions a project.
    mentioned_project = None

    for project in all_projects:
        normalized_name = normalize_name(project.name)

        if normalized_name in normalize_name(question):
            mentioned_project = project
            break

    # A project was mentioned, but the user cannot access it.
    if (
        mentioned_project is not None
        and mentioned_project.id not in {
            project.id for project in accessible_projects
        }
    ):
        return {
            "access_denied": True
        }

    project_name = (
        mentioned_project.name
        if mentioned_project is not None
        else None
    )

    # Detect task status.
    status_filter = None

    statuses = [
        "pending",
        "in_progress",
        "completed",
        "blocked"
    ]

    for status_value in statuses:
        if status_value.replace("_", " ") in question_lower:
            status_filter = status_value
            break

    # Detect tasks assigned to the authenticated employee.
    assigned_to_me = any(
        phrase in question_lower
        for phrase in [
            "assigned to me",
            "my tasks",
            "tasks for me",
            "assigned to myself"
        ]
    )

    # Detect overdue tasks.
    overdue_only = any(
        phrase in question_lower
        for phrase in [
            "overdue",
            "past due",
            "late tasks"
        ]
    )

    return {
        "access_denied": False,
        "project_name": project_name,
        "status_filter": status_filter,
        "assigned_to_me": assigned_to_me,
        "overdue_only": overdue_only
    }


# --------------------------------------------------
# TASK QUESTION ANSWERING
# --------------------------------------------------

def answer_task_question(
    question: str,
    user: User,
    db: Session
):
    """
    Retrieve authorized task records and build a deterministic answer.
    Task records are not sent to the LLM.
    """

    filters = detect_task_question(
        question=question,
        user=user,
        db=db
    )

    if filters is None:
        return None

    if filters["access_denied"]:
        return {
            "type": "task_answer",
            "answer": (
                "You do not have access to the project mentioned "
                "in your question."
            ),
            "tasks": [],
            "task_count": 0
        }

    tasks = get_tasks_for_user(
        user=user,
        db=db,
        project_name=filters["project_name"],
        status_filter=filters["status_filter"],
        assigned_to_me=filters["assigned_to_me"],
        overdue_only=filters["overdue_only"]
    )

    if not tasks:
        return {
            "type": "task_answer",
            "answer": "I couldn't find any tasks matching your request.",
            "tasks": [],
            "task_count": 0
        }

    # Special summary: overdue tasks grouped by project.
    question_lower = question.lower()

    if (
        filters["overdue_only"]
        and "which projects" in question_lower
    ):
        project_counts = {}

        for task in tasks:
            name = task["project_name"]
            project_counts[name] = project_counts.get(name, 0) + 1

        summary = [
            f"{name}: {count} overdue task(s)"
            for name, count in project_counts.items()
        ]

        answer = (
            "Here are the projects with overdue tasks:\n"
            + "\n".join(summary)
            + f"\n\nTotal overdue tasks: {len(tasks)}"
        )

    else:
        answer_lines = [
            f"I found {len(tasks)} task(s) matching your request:"
        ]

        for task in tasks[:20]:
            line = (
                f"\n- {task['title']}"
                f" | Project: {task['project_name']}"
                f" | Status: {task['status']}"
                f" | Priority: {task['priority']}"
            )

            if task["assignee_email"]:
                line += f" | Assigned to: {task['assignee_email']}"

            if task["due_date"]:
                line += f" | Due: {task['due_date']}"

            answer_lines.append(line)

        if len(tasks) > 20:
            answer_lines.append(
                f"\nShowing 20 of {len(tasks)} matching tasks."
            )

        answer = "\n".join(answer_lines)

    return {
        "type": "task_answer",
        "answer": answer,
        "tasks": tasks,
        "task_count": len(tasks)
    }


# --------------------------------------------------
# MAIN CHAT SERVICE
# --------------------------------------------------

def chat_with_assistant(
    question,
    user,
    db,
    conversation_id=None
):

    # 1. Create a new conversation or validate existing ownership.
    if conversation_id is None:
        conversation = create_conversation(db, user.id)
        conversation_id = conversation.id

    else:
        conversation = get_conversation(
            db,
            conversation_id,
            user.id
        )

        if not conversation:
            raise ValueError(
                "Conversation not found or access denied."
            )

    # 2. Load previous conversation messages.
    conversation_history = get_conversation_history(
        db,
        conversation_id
    )

    # 3. Save current user question.
    save_message(
        db,
        conversation_id,
        "user",
        question
    )

    # 4. Admin-only task creation preview.
    if (
        user.role == "super_admin"
        and looks_like_task_request(question)
    ):
        available_projects = [
            project.name
            for project in db.query(Project).all()
        ]

        intent_data = extract_task_intent(
            question=question,
            available_projects=available_projects
        )

        if intent_data.get("intent") == "create_task":
            result = prepare_task_preview(
                intent_data=intent_data,
                user=user,
                db=db
            )

            save_message(
                db,
                conversation_id,
                "assistant",
                result["answer"]
            )

            return {
                "conversation_id": conversation_id,
                "question": question,
                "answer": result["answer"],
                "type": result["type"],
                "task_preview": result["task_preview"],
                "sources": [],
                "retrieved_chunks": 0
            }

    # 5. Handle task-related questions.
    task_result = answer_task_question(
        question=question,
        user=user,
        db=db
    )

    if task_result is not None:
        save_message(
            db,
            conversation_id,
            "assistant",
            task_result["answer"]
        )

        return {
            "conversation_id": conversation_id,
            "question": question,
            "answer": task_result["answer"],
            "type": task_result["type"],
            "tasks": task_result["tasks"],
            "task_count": task_result["task_count"],
            "sources": [],
            "retrieved_chunks": 0
        }

    # 6. Normal permission-aware RAG flow.
    previous_questions = [
        message["content"]
        for message in conversation_history
        if message["role"] == "user"
    ]

    previous_questions = previous_questions[-3:]

    retrieval_question = " ".join(
        previous_questions + [question]
    )

    retrieved_chunks = retrieve_chunks(
        question=retrieval_question,
        user=user,
        db=db,
        top_k=5
    )

    # Only previous user messages are passed as conversation context.
    safe_conversation_history = [
        message
        for message in conversation_history
        if message["role"] == "user"
    ]

    answer = generate_answer(
        question=question,
        retrieved_chunks=retrieved_chunks,
        conversation_history=safe_conversation_history
    )

    # 7. Save assistant response.
    save_message(
        db,
        conversation_id,
        "assistant",
        answer
    )

    # 8. Prepare source citations.
    sources = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        sources.append({
            "source_id": f"S{index}",
            "document_id": int(chunk["document_id"]),
            "project_id": int(chunk["project_id"]),
            "filename": chunk["filename"],
            "version": int(chunk["version"]),
            "chunk_index": int(chunk["chunk_index"]),
            "relevance_score": float(chunk["score"])
        })

    # 9. Return normal RAG response.
    return {
        "conversation_id": conversation_id,
        "question": question,
        "answer": answer,
        "type": "answer",
        "task_preview": None,
        "sources": sources,
        "retrieved_chunks": len(retrieved_chunks)
    }
