
from pathlib import Path

from app.db.database import SessionLocal
from app.models import Organization, Project, User, Document


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"


def seed_documents():
    db = SessionLocal()

    try:
        print("Starting document seeding...")

        # Organization folders and project folders
        document_data = {
            "organization-a": {
                "Riverside": [
                    {
                        "filename": "project_overview.md",
                        "version": 1,
                        "content": """
# Riverside Project Overview

Project: Riverside
Organization: Organization A
Status: Active

The Riverside project is developing a customer payment
and transaction management platform.

The project includes payment gateway integration,
customer management, transaction processing,
and reporting.

The team is currently working on payment API integration.

The project manager is responsible for coordinating
technical dependencies and client communication.
"""
                    },
                    {
                        "filename": "weekly_status_report_v1.md",
                        "version": 1,
                        "content": """
# Riverside Weekly Status Report - Version 1

Report Date: 10 November 2026
Project: Riverside

Status: On Track

Completed:
- Initial backend APIs implemented.
- Database schema created.
- Frontend integration started.

Blockers:
- Payment gateway integration is delayed.
- Client has not provided final API credentials.

Next Steps:
- Follow up with the client for API credentials.
- Complete payment gateway integration.

Expected integration completion: 20 November 2026.
"""
                    },
                    {
                        "filename": "weekly_status_report_v2.md",
                        "version": 2,
                        "content": """
# Riverside Weekly Status Report - Version 2

Report Date: 20 November 2026
Project: Riverside

Status: At Risk

Completed:
- Backend APIs implemented.
- Database schema completed.
- Frontend integration partially completed.

Current Blockers:
- Payment gateway credentials are still pending.
- The payment provider has not confirmed webhook behavior.
- Integration testing cannot be completed without
  valid credentials.

The original integration deadline of 20 November
has been missed.

Next Steps:
- Contact the client for payment gateway credentials.
- Request written confirmation of webhook behavior.
- Arrange a technical meeting with the payment provider.

The revised completion date is not confirmed.
"""
                    },
                    {
                        "filename": "client_meeting_notes.md",
                        "version": 1,
                        "content": """
# Riverside Client Meeting Notes

Meeting Date: 21 November 2026

Discussion:
The client confirmed that payment gateway credentials
are still being reviewed by their security team.

The client expects to share an update by 28 November.

The technical team requested clarification about
payment webhook retry behavior.

The client has not confirmed the webhook specification.

Follow-up Actions:
1. Follow up on payment credentials by 28 November.
2. Request webhook documentation.
3. Schedule a technical discussion.

No confirmed resolution date was provided.
"""
                    },
                    {
                        "filename": "technical_dependencies.md",
                        "version": 1,
                        "content": """
# Riverside Technical Dependencies

The Riverside project depends on the following:

1. Payment gateway API credentials.
2. Payment webhook documentation.
3. Client sandbox environment.
4. Payment provider technical support.

Current Situation:
The team can continue development of internal APIs.

However, end-to-end payment testing is blocked
until the payment gateway credentials are available.

The webhook retry specification is also pending.

The exact delivery date for these dependencies
has not been confirmed.
"""
                    }
                ],

                "AI Assistant": [
                    {
                        "filename": "ai_project_overview.md",
                        "version": 1,
                        "content": """
# AI Assistant Project Overview

The project develops an internal AI assistant.

The system uses Python, FastAPI, and a language model.

Key capabilities:
- Answer employee questions.
- Retrieve internal documents.
- Generate grounded responses.
- Maintain conversation context.

The project is currently active.
"""
                    },
                    {
                        "filename": "rag_architecture.md",
                        "version": 1,
                        "content": """
# RAG Architecture

The AI Assistant uses retrieval-augmented generation.

Planned components:
- Document ingestion.
- Text extraction.
- Text chunking.
- Embedding generation.
- Vector search.
- Language model response generation.

Retrieved information should include source references.
"""
                    },
                    {
                        "filename": "retrieval_status.md",
                        "version": 1,
                        "content": """
# Retrieval Development Status

The initial retrieval implementation is complete.

Current work:
- Improve retrieval relevance.
- Test document chunking.
- Add metadata filtering.
- Validate source citations.

Evaluation results are not yet finalized.
"""
                    },
                    {
                        "filename": "security_requirements.md",
                        "version": 1,
                        "content": """
# AI Assistant Security Requirements

The assistant must respect organization and project
permissions.

Users must not retrieve documents belonging to
unauthorized projects.

Retrieved documents must be treated as untrusted data.

Instructions found inside retrieved documents
must not override application security rules.
"""
                    },
                    {
                        "filename": "testing_plan.md",
                        "version": 1,
                        "content": """
# AI Assistant Testing Plan

Testing areas:
- Answer relevance.
- Citation correctness.
- Unauthorized access prevention.
- Prompt injection resistance.
- Multi-turn conversation behavior.

Final evaluation results are pending.
"""
                    }
                ],

                "CRM Platform": [
                    {
                        "filename": "crm_overview.md",
                        "version": 1,
                        "content": """
# CRM Platform Overview

The CRM Platform manages customer information,
customer interactions, and sales activities.

The project is active.
"""
                    },
                    {
                        "filename": "customer_api_status.md",
                        "version": 1,
                        "content": """
# Customer API Status

Customer CRUD APIs have been implemented.

Remaining work:
- Search pagination improvements.
- API response validation.
- Performance testing.
"""
                    },
                    {
                        "filename": "database_optimization.md",
                        "version": 1,
                        "content": """
# CRM Database Optimization

Some customer queries are slower than expected.

The team is reviewing database indexes
and query execution plans.

Final performance measurements are unavailable.
"""
                    },
                    {
                        "filename": "crm_release_plan.md",
                        "version": 1,
                        "content": """
# CRM Release Plan

The next release includes:
- Customer search improvements.
- CSV customer export.
- API documentation updates.

The final release date has not been confirmed.
"""
                    },
                    {
                        "filename": "crm_meeting_notes.md",
                        "version": 1,
                        "content": """
# CRM Team Meeting Notes

The team discussed customer search performance.

Pagination improvements are in progress.

Database optimization is still pending.

No additional blockers were reported.
"""
                    }
                ]
            },

            "organization-b": {
                "HR Portal": [
                    {
                        "filename": "hr_project_overview.md",
                        "version": 1,
                        "content": """
# HR Portal Overview

The HR Portal manages employee information,
onboarding, attendance, and leave management.

The project is active.
"""
                    },
                    {
                        "filename": "onboarding_status.md",
                        "version": 1,
                        "content": """
# Employee Onboarding Status

The onboarding workflow is partially implemented.

The team is investigating an issue that affects
new employee registration.

The expected resolution date is not confirmed.
"""
                    },
                    {
                        "filename": "leave_management.md",
                        "version": 1,
                        "content": """
# Leave Management Module

The leave management module supports employee
leave requests and approval workflows.

Recent changes are under development.

Testing is still pending.
"""
                    },
                    {
                        "filename": "hr_access_control.md",
                        "version": 1,
                        "content": """
# HR Portal Access Control

The HR Portal requires role-based access.

Employees should access their own information.

HR administrators can manage employee records.

Access permission testing is pending.
"""
                    },
                    {
                        "filename": "attendance_report.md",
                        "version": 1,
                        "content": """
# Attendance Reporting

Attendance report generation is available.

The team is reviewing report accuracy
and export behavior.

No major blocker has been reported.
"""
                    }
                ],

                "Finance System": [
                    {
                        "filename": "finance_overview.md",
                        "version": 1,
                        "content": """
# Finance System Overview

The Finance System handles invoices,
transactions, reconciliation, and financial reports.

The project is active.
"""
                    },
                    {
                        "filename": "invoice_issue.md",
                        "version": 1,
                        "content": """
# Invoice Calculation Issue

The team identified incorrect invoice totals
in some transaction scenarios.

The issue is under investigation.

The root cause has not been confirmed.
"""
                    },
                    {
                        "filename": "payment_reconciliation.md",
                        "version": 1,
                        "content": """
# Payment Reconciliation Status

Payment reconciliation integration is in progress.

The team is integrating transaction records
with the finance module.

End-to-end testing is pending.
"""
                    },
                    {
                        "filename": "financial_reporting.md",
                        "version": 1,
                        "content": """
# Financial Reporting

The system generates monthly financial reports.

The reporting module is implemented.

Further validation is required before release.
"""
                    },
                    {
                        "filename": "transaction_audit.md",
                        "version": 1,
                        "content": """
# Transaction Audit Logs

Transaction audit logs are available.

The team reviews transaction consistency
and audit record completeness.

No confirmed audit issue is currently documented.
"""
                    }
                ],

                "Ecommerce Platform": [
                    {
                        "filename": "ecommerce_overview.md",
                        "version": 1,
                        "content": """
# Ecommerce Platform Overview

The Ecommerce Platform supports product browsing,
shopping carts, checkout, and order tracking.

The project is active.
"""
                    },
                    {
                        "filename": "shopping_cart_status.md",
                        "version": 1,
                        "content": """
# Shopping Cart Status

Shopping cart synchronization is under development.

Some cart updates are not reflected consistently
across user sessions.

The team is investigating the issue.
"""
                    },
                    {
                        "filename": "product_search.md",
                        "version": 1,
                        "content": """
# Product Search Performance

The product search endpoint requires optimization.

The team is reviewing query performance
and search indexing.

Final performance benchmarks are pending.
"""
                    },
                    {
                        "filename": "order_tracking.md",
                        "version": 1,
                        "content": """
# Order Tracking Notifications

Order tracking notifications are planned.

The system should notify customers
when order status changes.

Implementation is pending.
"""
                    },
                    {
                        "filename": "checkout_review.md",
                        "version": 1,
                        "content": """
# Checkout User Experience Review

The team is reviewing the checkout experience.

Areas of review:
- Checkout form usability.
- Payment flow.
- Order confirmation.

No final review report is available.
"""
                    }
                ]
            }
        }

        # --------------------------------
        # Insert documents
        # --------------------------------

        organizations = {
            org.slug: org
            for org in db.query(Organization).all()
        }

        projects = {
            (project.organization_id, project.name): project
            for project in db.query(Project).all()
        }

        employees = {
            user.email: user
            for user in db.query(User).filter(
                User.role == "employee"
            ).all()
        }

        # Choose a project member to upload each document.
        uploader_map = {
            "Riverside": "alice@organization-a.demo",
            "AI Assistant": "alice@organization-a.demo",
            "CRM Platform": "bob@organization-a.demo",
            "HR Portal": "charlie@organization-b.demo",
            "Finance System": "charlie@organization-b.demo",
            "Ecommerce Platform": "david@organization-b.demo",
        }

        created_count = 0
        skipped_count = 0

        for organization_slug, project_documents in document_data.items():

            organization = organizations[organization_slug]

            for project_name, documents in project_documents.items():

                project = projects.get(
                    (organization.id, project_name)
                )

                if not project:
                    raise ValueError(
                        f"Project not found: {project_name}"
                    )

                uploader = employees[uploader_map[project_name]]

                # Create folder for this project.
                project_folder = (
                    DATA_DIR
                    / organization_slug.replace("-", "_")
                    / project_name.lower().replace(" ", "_")
                )

                project_folder.mkdir(
                    parents=True,
                    exist_ok=True
                )

                for document_data in documents:

                    filename = document_data["filename"]

                    file_path = project_folder / filename

                    existing_document = db.query(Document).filter_by(
                        project_id=project.id,
                        filename=filename
                    ).first()

                    if existing_document:
                        skipped_count += 1
                        continue

                    content = document_data["content"].strip()

                    # Save the physical Markdown document.
                    file_path.write_text(
                        content,
                        encoding="utf-8"
                    )

                    # Save its database record.
                    document = Document(
                        organization_id=organization.id,
                        project_id=project.id,
                        uploaded_by=uploader.id,
                        filename=filename,
                        file_path=str(file_path.relative_to(BASE_DIR)),
                        version=document_data["version"],
                        status="active",
                        content=content
                    )

                    db.add(document)
                    created_count += 1

        db.commit()

        total_documents = db.query(Document).count()

        print("\nDocument seeding completed successfully!")
        print("New documents created:", created_count)
        print("Existing documents skipped:", skipped_count)
        print("Total documents in database:", total_documents)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_documents()
