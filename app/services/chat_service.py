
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

from app.models import (
    User,
    Project,
    ProjectMembership,
    ActionPreview
)


def looks_like_task_request(question: str) -> bool:
    """
    Basic check to avoid calling the task-intent LLM
    for every ordinary admin question.
    """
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
    Validate the LLM-extracted task details against the database
    and create a pending preview. This function does NOT create
    the actual Task.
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

    # Resolve project name against actual database records.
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

    # Validate task title.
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

    # Resolve and validate the assignee.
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

    # Create only a pending preview.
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

    # 4. Task-intent extraction is available only to Platform Admin.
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

    # 5. Normal permission-aware RAG flow.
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

    # 6. Save assistant response.
    save_message(
        db,
        conversation_id,
        "assistant",
        answer
    )

    # 7. Prepare source citations.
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

    # 8. Return normal RAG response.
    return {
        "conversation_id": conversation_id,
        "question": question,
        "answer": answer,
        "type": "answer",
        "task_preview": None,
        "sources": sources,
        "retrieved_chunks": len(retrieved_chunks)
    }
