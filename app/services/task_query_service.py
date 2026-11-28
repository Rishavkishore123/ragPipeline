
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import Task, Project, User
from app.core.permissions import get_accessible_projects


def get_tasks_for_user(
    user: User,
    db: Session,
    project_name: str | None = None,
    status_filter: str | None = None,
    assigned_to_me: bool = False,
    overdue_only: bool = False
):
    """
    Retrieve tasks visible to the authenticated user.

    Authorization is applied at the database level before
    task records are returned to the caller.
    """

    # 1. Determine projects accessible to the current user.
    accessible_projects = get_accessible_projects(
        current_user=user,
        db=db
    )

    accessible_project_ids = [
        project.id for project in accessible_projects
    ]

    # No accessible projects means no accessible tasks.
    if not accessible_project_ids:
        return []

    # 2. Start with tasks belonging only to accessible projects.
    query = (
        db.query(Task, Project, User)
        .join(Project, Task.project_id == Project.id)
        .outerjoin(User, Task.assigned_to == User.id)
        .filter(Task.project_id.in_(accessible_project_ids))
    )

    # 3. Optional project filter.
    if project_name:
        query = query.filter(
            Project.name.ilike(project_name.strip())
        )

    # 4. Optional status filter.
    if status_filter:
        query = query.filter(
            Task.status.ilike(status_filter.strip())
        )

    # 5. Only tasks assigned to the authenticated user.
    if assigned_to_me:
        query = query.filter(
            Task.assigned_to == user.id
        )

    # 6. Only overdue tasks.
    if overdue_only:
        now = datetime.now(timezone.utc)

        query = query.filter(
            Task.due_date.isnot(None),
            Task.due_date < now,
            Task.status.notin_(["completed"])
        )

    # 7. Execute the authorized database query.
    results = query.order_by(Task.created_at.desc()).all()

    # 8. Return structured task information.
    tasks = []

    for task, project, assignee in results:
        tasks.append({
            "task_id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "project_id": project.id,
            "project_name": project.name,
            "assigned_to": task.assigned_to,
            "assignee_email": (
                assignee.email if assignee else None
            ),
            "due_date": (
                task.due_date.isoformat()
                if task.due_date else None
            ),
            "created_at": (
                task.created_at.isoformat()
                if task.created_at else None
            )
        })

    return tasks
