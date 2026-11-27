
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import get_current_user
from app.core.permissions import get_authorized_project

from app.models import (
    User,
    ProjectMembership,
    ActionPreview,
    Task,
)


router = APIRouter(
    prefix="/action-previews",
    tags=["Action Previews"]
)


# -----------------------------
# Request schemas
# -----------------------------

class ActionPreviewRequest(BaseModel):
    project_id: int
    title: str = Field(min_length=3, max_length=200)
    description: str | None = None
    assigned_to: int | None = None


# -----------------------------
# Helper functions
# -----------------------------

def require_admin(current_user: User):
    if current_user.role != "super_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the platform admin can create and confirm tasks."
        )


def validate_assignee(
    assigned_to: int | None,
    project,
    db: Session
):
    if assigned_to is None:
        return

    employee = db.query(User).filter(
        User.id == assigned_to,
        User.is_active == True,
        User.organization_id == project.organization_id,
        User.role == "employee"
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or inactive employee for this organization."
        )

    membership = db.query(ProjectMembership).filter(
        ProjectMembership.user_id == employee.id,
        ProjectMembership.project_id == project.id
    ).first()

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The employee is not a member of this project."
        )


def to_utc(value: datetime) -> datetime:
    """Normalize SQLite's potentially naive datetime to UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def preview_response(preview: ActionPreview):
    return {
        "id": preview.id,
        "created_by": preview.created_by,
        "organization_id": preview.organization_id,
        "project_id": preview.project_id,
        "assigned_to": preview.assigned_to,
        "title": preview.title,
        "description": preview.description,
        "status": preview.status,
        "expires_at": preview.expires_at,
        "created_at": preview.created_at,
        "confirmed_at": preview.confirmed_at
    }


# -----------------------------
# 1. Create task preview
# -----------------------------

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_action_preview(
    request: ActionPreviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    require_admin(current_user)

    # Validate project access
    project = get_authorized_project(
        request.project_id,
        current_user,
        db
    )

    if project.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot create a task for an inactive project."
        )

    # Validate assigned employee
    validate_assignee(
        request.assigned_to,
        project,
        db
    )

    now = datetime.now(timezone.utc)

    preview = ActionPreview(
        created_by=current_user.id,
        organization_id=project.organization_id,
        project_id=project.id,
        assigned_to=request.assigned_to,
        title=request.title,
        description=request.description,
        status="pending",
        created_at=now,
        expires_at=now + timedelta(minutes=15)
    )

    db.add(preview)
    db.commit()
    db.refresh(preview)

    return {
        "message": "Task preview created. Confirmation is required.",
        "preview": preview_response(preview)
    }


# -----------------------------
# 2. Get task preview
# -----------------------------

@router.get("/{preview_id}")
def get_action_preview(
    preview_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    require_admin(current_user)

    preview = db.query(ActionPreview).filter(
        ActionPreview.id == preview_id,
        ActionPreview.created_by == current_user.id
    ).first()

    if preview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action preview not found."
        )

    return preview_response(preview)


# -----------------------------
# 3. Confirm and create task
# -----------------------------

@router.post("/{preview_id}/confirm")
def confirm_action_preview(
    preview_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    require_admin(current_user)

    preview = db.query(ActionPreview).filter(
        ActionPreview.id == preview_id,
        ActionPreview.created_by == current_user.id
    ).first()

    if preview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action preview not found."
        )

    if preview.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"This preview is already {preview.status}."
        )

    now = datetime.now(timezone.utc)

    # Check preview expiration
    if to_utc(preview.expires_at) <= now:
        preview.status = "expired"
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="This preview has expired. Please create a new preview."
        )

    # Recheck project permissions at confirmation time
    project = get_authorized_project(
        preview.project_id,
        current_user,
        db
    )

    if project.organization_id != preview.organization_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project organization has changed."
        )

    if project.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot create a task for an inactive project."
        )

    # Recheck assigned employee eligibility
    validate_assignee(
        preview.assigned_to,
        project,
        db
    )

    # Atomically claim the pending preview.
    # Only one request can change pending to confirmed.
    result = db.execute(
        update(ActionPreview)
        .where(
            ActionPreview.id == preview_id,
            ActionPreview.created_by == current_user.id,
            ActionPreview.status == "pending"
        )
        .values(
            status="confirmed",
            confirmed_at=now
        )
        .execution_options(synchronize_session=False)
    )

    if result.rowcount != 1:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This preview has already been processed."
        )

    # Create the actual task using the exact preview values
    task = Task(
        project_id=preview.project_id,
        assigned_to=preview.assigned_to,
        title=preview.title,
        description=preview.description,
        status="pending",
        priority="medium"
    )

    db.add(task)

    try:
        db.commit()
        db.refresh(task)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Task creation failed. The preview was not confirmed."
        )

    return {
        "message": "Task successfully created.",
        "task": {
            "id": task.id,
            "project_id": task.project_id,
            "assigned_to": task.assigned_to,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority
        }
    }
