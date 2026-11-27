
from app.db.database import SessionLocal
from app.models import Organization, User, Project, Task


def seed_tasks():
    db = SessionLocal()

    try:
        print("Starting task seeding...")

        # Find employees
        employees = {
            user.email: user
            for user in db.query(User).filter(
                User.role == "employee"
            ).all()
        }

        # Find projects
        projects = {
            project.name: project
            for project in db.query(Project).all()
        }

        # Synthetic task dataset
        tasks_data = [
            # Organization A - Riverside
            {
                "project": "Riverside",
                "title": "Resolve payment gateway timeout",
                "description": "Investigate payment API timeout errors.",
                "assigned_to": "alice@organization-a.demo",
                "status": "in_progress",
                "priority": "high"
            },
            {
                "project": "Riverside",
                "title": "Review client feedback",
                "description": "Review pending feedback from the client.",
                "assigned_to": "alice@organization-a.demo",
                "status": "pending",
                "priority": "medium"
            },
            {
                "project": "Riverside",
                "title": "Update project documentation",
                "description": "Update the technical project documentation.",
                "assigned_to": None,
                "status": "pending",
                "priority": "low"
            },
            {
                "project": "Riverside",
                "title": "Investigate API integration delay",
                "description": "Identify the cause of the delayed API integration.",
                "assigned_to": "alice@organization-a.demo",
                "status": "blocked",
                "priority": "high"
            },

            # Organization A - AI Assistant
            {
                "project": "AI Assistant",
                "title": "Improve RAG retrieval accuracy",
                "description": "Evaluate retrieval quality and improve relevant results.",
                "assigned_to": "alice@organization-a.demo",
                "status": "in_progress",
                "priority": "high"
            },
            {
                "project": "AI Assistant",
                "title": "Implement conversation memory",
                "description": "Add context retention for multi-turn conversations.",
                "assigned_to": "bob@organization-a.demo",
                "status": "pending",
                "priority": "medium"
            },
            {
                "project": "AI Assistant",
                "title": "Test prompt injection protection",
                "description": "Test malicious instructions inside retrieved documents.",
                "assigned_to": "bob@organization-a.demo",
                "status": "in_progress",
                "priority": "high"
            },
            {
                "project": "AI Assistant",
                "title": "Add response citations",
                "description": "Include document references in assistant responses.",
                "assigned_to": None,
                "status": "pending",
                "priority": "medium"
            },

            # Organization A - CRM Platform
            {
                "project": "CRM Platform",
                "title": "Fix customer search pagination",
                "description": "Correct pagination in customer search API.",
                "assigned_to": "bob@organization-a.demo",
                "status": "in_progress",
                "priority": "medium"
            },
            {
                "project": "CRM Platform",
                "title": "Optimize database indexes",
                "description": "Review slow queries and optimize indexes.",
                "assigned_to": "bob@organization-a.demo",
                "status": "pending",
                "priority": "high"
            },
            {
                "project": "CRM Platform",
                "title": "Review CRM API documentation",
                "description": "Check API documentation for missing endpoints.",
                "assigned_to": None,
                "status": "completed",
                "priority": "low"
            },
            {
                "project": "CRM Platform",
                "title": "Add customer export functionality",
                "description": "Implement CSV export for customer records.",
                "assigned_to": "bob@organization-a.demo",
                "status": "pending",
                "priority": "medium"
            },

            # Organization B - HR Portal
            {
                "project": "HR Portal",
                "title": "Fix employee onboarding workflow",
                "description": "Resolve issues in the new employee onboarding process.",
                "assigned_to": "charlie@organization-b.demo",
                "status": "in_progress",
                "priority": "high"
            },
            {
                "project": "HR Portal",
                "title": "Update leave management module",
                "description": "Implement changes to employee leave management.",
                "assigned_to": "charlie@organization-b.demo",
                "status": "pending",
                "priority": "medium"
            },
            {
                "project": "HR Portal",
                "title": "Review employee access permissions",
                "description": "Audit access permissions for HR users.",
                "assigned_to": None,
                "status": "pending",
                "priority": "high"
            },
            {
                "project": "HR Portal",
                "title": "Improve attendance reporting",
                "description": "Improve attendance report generation.",
                "assigned_to": "charlie@organization-b.demo",
                "status": "completed",
                "priority": "low"
            },

            # Organization B - Finance System
            {
                "project": "Finance System",
                "title": "Investigate invoice calculation issue",
                "description": "Investigate incorrect invoice totals.",
                "assigned_to": "charlie@organization-b.demo",
                "status": "blocked",
                "priority": "high"
            },
            {
                "project": "Finance System",
                "title": "Integrate payment reconciliation",
                "description": "Integrate payment reconciliation with the finance module.",
                "assigned_to": "david@organization-b.demo",
                "status": "in_progress",
                "priority": "high"
            },
            {
                "project": "Finance System",
                "title": "Generate monthly financial report",
                "description": "Prepare the monthly financial summary.",
                "assigned_to": "david@organization-b.demo",
                "status": "pending",
                "priority": "medium"
            },
            {
                "project": "Finance System",
                "title": "Review transaction audit logs",
                "description": "Review transaction logs for inconsistencies.",
                "assigned_to": None,
                "status": "completed",
                "priority": "low"
            },

            # Organization B - Ecommerce Platform
            {
                "project": "Ecommerce Platform",
                "title": "Fix shopping cart synchronization",
                "description": "Resolve cart synchronization issues.",
                "assigned_to": "david@organization-b.demo",
                "status": "in_progress",
                "priority": "high"
            },
            {
                "project": "Ecommerce Platform",
                "title": "Improve product search performance",
                "description": "Optimize product search response time.",
                "assigned_to": "david@organization-b.demo",
                "status": "pending",
                "priority": "medium"
            },
            {
                "project": "Ecommerce Platform",
                "title": "Add order tracking notifications",
                "description": "Send notifications when order status changes.",
                "assigned_to": None,
                "status": "pending",
                "priority": "medium"
            },
            {
                "project": "Ecommerce Platform",
                "title": "Review checkout user experience",
                "description": "Review and improve the checkout flow.",
                "assigned_to": "david@organization-b.demo",
                "status": "completed",
                "priority": "low"
            }
        ]

        created_count = 0
        skipped_count = 0

        for data in tasks_data:
            project = projects.get(data["project"])

            if not project:
                raise ValueError(
                    f"Project not found: {data['project']}"
                )

            employee = None

            if data["assigned_to"]:
                employee = employees.get(data["assigned_to"])

                if not employee:
                    raise ValueError(
                        f"Employee not found: {data['assigned_to']}"
                    )

                # Verify that the employee belongs to this project.
                membership_exists = any(
                    membership.user_id == employee.id
                    for membership in project.memberships
                ) if hasattr(project, "memberships") else None

                # Check membership directly from the database.
                from app.models import ProjectMembership

                membership_exists = db.query(
                    ProjectMembership
                ).filter_by(
                    user_id=employee.id,
                    project_id=project.id
                ).first()

                if not membership_exists:
                    raise ValueError(
                        f"{employee.email} is not a member of "
                        f"{project.name}"
                    )

            # Avoid duplicate tasks when rerunning this script.
            existing_task = db.query(Task).filter_by(
                project_id=project.id,
                title=data["title"]
            ).first()

            if existing_task:
                skipped_count += 1
                continue

            task = Task(
                project_id=project.id,
                title=data["title"],
                description=data["description"],
                assigned_to=employee.id if employee else None,
                status=data["status"],
                priority=data["priority"]
            )

            db.add(task)
            created_count += 1

        db.commit()

        total_tasks = db.query(Task).count()

        print("\nTask seeding completed successfully!")
        print("New tasks created:", created_count)
        print("Existing tasks skipped:", skipped_count)
        print("Total tasks in database:", total_tasks)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_tasks()
