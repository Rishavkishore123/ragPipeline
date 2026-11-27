
from pinecone import DenseVectorQuery

from app.core.pinecone_client import pc, PINECONE_INDEX_NAME
from app.models import Project, ProjectMembership
from app.rag.embeddings import model


NAMESPACE = "comzent-documents"


def get_user_project_ids(db, user):
    """
    Return project IDs the authenticated user is allowed to access.
    """

    # Global admin can access projects in both organizations.
    if user.role == "super_admin":
        projects = db.query(Project.id).all()
        return [project_id for (project_id,) in projects]

    # Employees can access only their own organization
    # and projects they belong to.
    memberships = (
        db.query(ProjectMembership.project_id)
        .join(Project, Project.id == ProjectMembership.project_id)
        .filter(
            ProjectMembership.user_id == user.id,
            Project.organization_id == user.organization_id
        )
        .all()
    )

    return [project_id for (project_id,) in memberships]


def retrieve_chunks(question, user, db, top_k=5):
    """
    Retrieve relevant chunks using authenticated user's permissions.
    """

    # 1. Get authorized project IDs from the database.
    allowed_project_ids = get_user_project_ids(db, user)

    # Never search without an authorization scope.
    if not allowed_project_ids:
        return []

    # 2. Generate an embedding for the user's question.
    query_vector = model.encode(
        [question],
        normalize_embeddings=True
    )[0].tolist()

    # 3. Build a server-side permission filter.
    permission_filter = {
        "project_id": {
            "$in": allowed_project_ids
        }
    }

    # 4. Connect to Pinecone.
    index = pc.index(name=PINECONE_INDEX_NAME)

    # 5. Search only authorized project documents.
    response = index.documents.search(
        namespace=NAMESPACE,
        top_k=top_k,
        score_by=[
            DenseVectorQuery(
                field="embedding",
                values=query_vector
            )
        ],
        filter=permission_filter,
        include_fields=[
            "content",
            "document_id",
            "organization_id",
            "project_id",
            "filename",
            "version",
            "chunk_index",
            "organization",
            "project"
        ]
    )

    # 6. Return retrieved chunks with citation metadata.
    results = []

    for match in response.matches:
        results.append({
            "chunk_id": match.id,
            "score": match.score,
            "content": match.get("content"),
            "document_id": match.get("document_id"),
            "organization_id": match.get("organization_id"),
            "project_id": match.get("project_id"),
            "filename": match.get("filename"),
            "version": match.get("version"),
            "chunk_index": match.get("chunk_index"),
            "organization": match.get("organization"),
            "project": match.get("project")
        })

    return results
