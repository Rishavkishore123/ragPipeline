
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import User, Project, ProjectMembership


def get_accessible_projects(
    current_user: User,
    db: Session
):
    """
    Return projects the authenticated user is allowed to access.
    """

    # Global platform admin can access all projects.
    if current_user.role == "super_admin":
        return db.query(Project).all()

    # Employees must belong to an organization.
    if (
        current_user.role != "employee"
        or current_user.organization_id is None
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid user role or organization"
        )

    # Return only projects where the employee has membership.
    projects = (
        db.query(Project)
        .join(
            ProjectMembership,
            Project.id == ProjectMembership.project_id
        )
        .filter(
            ProjectMembership.user_id == current_user.id,
            Project.organization_id == current_user.organization_id
        )
        .all()
    )

    return projects


def get_authorized_project(
    project_id: int,
    current_user: User,
    db: Session
):
    """
    Return one project only if the current user can access it.
    """

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Platform admin can access projects in both organizations.
    if current_user.role == "super_admin":
        return project

    # Employees must belong to the project's organization.
    if (
        current_user.role != "employee"
        or current_user.organization_id != project.organization_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this project"
        )

    # Check project membership.
    membership = db.query(ProjectMembership).filter(
        ProjectMembership.user_id == current_user.id,
        ProjectMembership.project_id == project.id
    ).first()

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this project"
        )

    return project
