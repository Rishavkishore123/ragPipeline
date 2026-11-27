
import hashlib
import secrets

from app.db.database import SessionLocal
from app.models import (
    Organization,
    User,
    Project,
    ProjectMembership,
)


# Demo password for all synthetic users.
# This is only for local assignment testing.
DEMO_PASSWORD = "DemoPass123!"


def hash_password(password: str) -> str:
    """Hash a password using PBKDF2."""

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600_000
    ).hex()

    return f"pbkdf2_sha256$600000${salt}${password_hash}"


def seed_database():
    db = SessionLocal()

    try:
        print("Starting database seeding...")

        # --------------------------------
        # 1. Create organizations
        # --------------------------------

        organizations_data = [
            {
                "name": "Organization A",
                "slug": "organization-a"
            },
            {
                "name": "Organization B",
                "slug": "organization-b"
            }
        ]

        organizations = {}

        for data in organizations_data:
            organization = db.query(Organization).filter_by(
                slug=data["slug"]
            ).first()

            if not organization:
                organization = Organization(**data)
                db.add(organization)
                db.flush()

            organizations[data["slug"]] = organization

        # --------------------------------
        # 2. Create projects
        # --------------------------------

        projects_data = {
            "organization-a": [
                "Riverside",
                "AI Assistant",
                "CRM Platform"
            ],
            "organization-b": [
                "HR Portal",
                "Finance System",
                "Ecommerce Platform"
            ]
        }

        projects = {}

        for organization_slug, project_names in projects_data.items():
            organization = organizations[organization_slug]

            for project_name in project_names:
                project = db.query(Project).filter_by(
                    organization_id=organization.id,
                    name=project_name
                ).first()

                if not project:
                    project = Project(
                        organization_id=organization.id,
                        name=project_name,
                        description=f"{project_name} project",
                        status="active"
                    )
                    db.add(project)
                    db.flush()

                projects[project_name] = project

        # --------------------------------
        # 3. Create one global super admin
        # --------------------------------

        admin_email = "admin@comzent.demo"

        admin = db.query(User).filter_by(
            email=admin_email
        ).first()

        if not admin:
            admin = User(
                organization_id=None,
                name="Platform Admin",
                email=admin_email,
                password_hash=hash_password(DEMO_PASSWORD),
                role="super_admin",
                is_active=True
            )

            db.add(admin)

        # --------------------------------
        # 4. Create employees
        # --------------------------------

        employees_data = [
            {
                "name": "Alice",
                "email": "alice@organization-a.demo",
                "organization": "organization-a"
            },
            {
                "name": "Bob",
                "email": "bob@organization-a.demo",
                "organization": "organization-a"
            },
            {
                "name": "Charlie",
                "email": "charlie@organization-b.demo",
                "organization": "organization-b"
            },
            {
                "name": "David",
                "email": "david@organization-b.demo",
                "organization": "organization-b"
            }
        ]

        employees = {}

        for data in employees_data:
            employee = db.query(User).filter_by(
                email=data["email"]
            ).first()

            if not employee:
                employee = User(
                    organization_id=organizations[
                        data["organization"]
                    ].id,
                    name=data["name"],
                    email=data["email"],
                    password_hash=hash_password(DEMO_PASSWORD),
                    role="employee",
                    is_active=True
                )

                db.add(employee)
                db.flush()

            employees[data["email"]] = employee

        # --------------------------------
        # 5. Create project memberships
        # --------------------------------

        memberships_data = {
            "alice@organization-a.demo": [
                "Riverside",
                "AI Assistant"
            ],
            "bob@organization-a.demo": [
                "AI Assistant",
                "CRM Platform"
            ],
            "charlie@organization-b.demo": [
                "HR Portal",
                "Finance System"
            ],
            "david@organization-b.demo": [
                "Finance System",
                "Ecommerce Platform"
            ]
        }

        for employee_email, project_names in memberships_data.items():
            employee = employees[employee_email]

            for project_name in project_names:
                project = projects[project_name]

                membership = db.query(ProjectMembership).filter_by(
                    user_id=employee.id,
                    project_id=project.id
                ).first()

                if not membership:
                    membership = ProjectMembership(
                        user_id=employee.id,
                        project_id=project.id
                    )
                    db.add(membership)

        # Save all changes
        db.commit()

        print("\nDatabase seeding completed successfully!")
        print("Organizations: 2")
        print("Projects: 6")
        print("Super admins: 1")
        print("Employees: 4")
        print("Project memberships: 8")

        print("\nDemo login password:", DEMO_PASSWORD)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
