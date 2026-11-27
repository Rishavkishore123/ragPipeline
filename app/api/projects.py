
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models import User
from app.core.dependencies import get_current_user
from app.core.permissions import (
    get_accessible_projects,
    get_authorized_project
)


router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)


@router.get("/")
def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    projects = get_accessible_projects(
        current_user,
        db
    )

    return [
        {
            "id": project.id,
            "name": project.name,
            "organization_id": project.organization_id,
            "status": project.status
        }
        for project in projects
    ]


@router.get("/{project_id}")
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = get_authorized_project(
        project_id,
        current_user,
        db
    )

    return {
        "id": project.id,
        "name": project.name,
        "organization_id": project.organization_id,
        "status": project.status,
        "description": project.description
    }
