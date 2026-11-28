Architecture
Client
  |
  v
FastAPI
  |
  +--> Authentication / JWT
  |       |
  |       v
  |    Current user from database
  |
  +--> Chat API
  |       |
  |       +--> Task question
  |       |      |
  |       |      v
  |       |   Permission-scoped SQL query
  |       |
  |       +--> Document question
  |              |
  |              v
  |       Authorized project IDs
  |              |
  |              v
  |       Pinecone retrieval
  |              |
  |              v
  |       Retrieved chunks + metadata
  |              |
  |              v
  |       LLM answer with source information
  |
  +--> Action Preview API
          |
          v
       Validate project and assignee
          |
          v
       Pending preview
          |
          v
       Explicit confirmation
          |
          v
       Recheck permissions and create task
Main source directories
app/
├── api/
│   ├── auth.py
│   ├── chat.py
│   ├── projects.py
│   └── action_previews.py
├── core/
│   ├── config.py
│   ├── dependencies.py
│   ├── permissions.py
│   ├── security.py
│   └── pinecone_client.py
├── db/
│   ├── database.py
│   ├── init_db.py
│   ├── seed.py
│   ├── seed_documents.py
│   └── seed_tasks.py
├── models/
│   ├── user.py
│   ├── organization.py
│   ├── project.py
│   ├── project_membership.py
│   ├── document.py
│   ├── task.py
│   ├── conversation.py
│   └── action_preview.py
├── rag/
│   ├── chunking.py
│   ├── embeddings.py
│   ├── ingestion.py
│   ├── retrieval.py
│   └── vector_store.py
└── services/
    ├── chat_service.py
    ├── conversation_service.py
    ├── llm_service.py
    └── task_query_service.py
Authorization model
Authorization is enforced on the server using the authenticated user's
database record. The client does not supply trusted organization or
project access claims.
  Role                                Access
  super_admin                       Can access projects across both
seeded organizations.
employee                          Can access only projects in their
own organization for which they
have a project membership.
The same project scope is used for task retrieval and is passed into
document retrieval. A conversation does not grant persistent access:
access is checked again using the current authenticated user on each
request.
Demo users
The seeded demo accounts use the shared demo password DemoPass123!.
  User              Email                           Role              Organization
  Admin             admin@comzent.demo            super_admin     Global

  Alice             alice@organization-a.demo     employee        Organization A

  Bob               bob@organization-a.demo       employee        Organization A

  Charlie           charlie@organization-b.demo   employee        Organization B
David             david@organization-b.demo     employee        Organization B
Project membership determines which projects each employee can access.
Memberships may be changed in the database to test permission
revocation.

Important: These are development-only credentials. Do not use them
in a deployed environment.
Synthetic demo data
The seeded dataset was designed around the assignment's two-organization
scenario.
- 2 organizations.
- 6 projects (3 per organization).
- 5 users (one global admin and four employees).
- 32 seeded documents.
- 24 seeded tasks at initial seed time.
Additional task records were created during manual testing, so the
current local database may contain more than the initial seed count.

The dataset includes document versions and scenarios intended to
exercise conflicting updates, stale information, duplicate content,
missing information, and prompt-injection handling. Use synthetic data
only.
Local setup
Prerequisites
- Windows, macOS, or Linux.
- Python 3.12 recommended (the project was run with Python 3.12).
- A Pinecone account and an index configured for the application's
  embedding schema.
- A Groq API key for live LLM responses.
The project was developed on Windows PowerShell.
1. Clone or extract the project
git clone <YOUR_REPOSITORY_URL>
cd <PROJECT_DIRECTORY>
If submitting a ZIP, extract it and open a terminal in the extracted
project directory.
2. Create and activate a virtual environment
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
On macOS/Linux:
python3.12 -m venv .venv
source .venv/bin/activate
3. Install dependencies
python -m pip install -r requirements.txt
For test execution, ensure pytest and HTTPX are installed:
python -m pip install pytest httpx
4. Configure environment variables
Create a .env file in the project root. Use the variable names
expected by app/core/config.py and app/core/pinecone_client.py.

At minimum, the live integrations require credentials for Groq and
Pinecone. Typical configuration values are:
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=comzent-ai-assistant
Check the configuration modules in this repository for the exact
variable names and any additional settings. Never commit .env or real
credentials.
5. Initialize and seed the database
The repository includes database initialization and seed scripts under
app/db/:
- app/db/init_db.py
- app/db/seed.py
- app/db/seed_documents.py
- app/db/seed_tasks.py
Run the scripts using the invocation supported by their
if __name__ == "__main__" blocks. For example, if they are module
entry points:
python -m app.db.init_db
python -m app.db.seed
python -m app.db.seed_documents
python -m app.db.seed_tasks
Run the seed process against a fresh development database or follow the
script's duplicate-handling behavior. Do not repeatedly seed a database
without checking whether the scripts are idempotent.
6. Ingest document embeddings
After the database has been seeded and Pinecone is configured, upload
the document chunks using:
python -m app.rag.vector_store
The ingestion process loads documents, chunks their content, generates
embeddings, and upserts records into the comzent-documents namespace
of the configured Pinecone index.
Run the application
From the project root with the virtual environment activated:
python -m uvicorn app.main:app --reload
Open:
- API root: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json
Swagger UI is the authoritative reference for the request and response
schemas exposed by the running application.
API usage
1. Login
The login endpoint accepts form-encoded data. The username field
contains the user's email address.
curl -X POST "http://127.0.0.1:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@organization-a.demo&password=DemoPass123!"
The response contains an access token. Use it as a bearer token for
protected endpoints.
2. Inspect the current user
curl "http://127.0.0.1:8000/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
3. Ask a project/document question
curl -X POST "http://127.0.0.1:8000/chat/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"What is the current status of the AI Assistant project?\"}"
For a follow-up question, include the conversation_id returned by the
previous response:
{
  "conversation_id": 12,
  "question": "What is blocking progress?"
}
4. Ask a task question
{
  "question": "Show me all tasks in my projects."
}
The task query returns records only from projects accessible to the
authenticated user. Questions such as "Show me all my tasks" filter
further to tasks assigned to that user.
5. Prepare and confirm a task
Task creation is restricted to the admin role. The assistant prepares an
action preview; it does not create a task merely because the LLM
identified task-creation intent.

The action preview API exposes:
- POST /action-previews/ --- prepare a task preview.
- GET /action-previews/{preview_id} --- retrieve a preview.
- POST /action-previews/{preview_id}/confirm --- confirm a pending
  preview.
Use Swagger UI to see the exact schema and required fields for the
preview and confirmation requests. A preview expires after 15 minutes.
Confirmation revalidates the project and assignee, and a previously
confirmed preview cannot be confirmed again to create a duplicate task.
RAG and retrieval
The current document question-answering flow is:
1. Identify the authenticated user.
2. Determine the projects accessible to that user.
3. Embed the user's question.
4. Search Pinecone in the comzent-documents namespace, constrained by
   authorized project IDs.
5. Return relevant chunks and metadata to the answer-generation
   service.
6. Generate an answer using the retrieved evidence and conversation
   context.
7. Return source metadata with the answer.
Pinecone records include metadata such as:
- document_id
- organization_id
- project_id
- filename
- version
- chunk_index
- content
The embedding model is sentence-transformers/all-MiniLM-L6-v2. The
vector index is configured for 384-dimensional vectors and cosine
similarity.
Task creation safety
The task creation workflow separates language-model interpretation from
database writes:
1. The chat service identifies a possible task-creation request.
2. The model extracts proposed task fields.
3. The service resolves and validates the project and assignee.
4. A pending action preview is stored with an expiry time.
5. The user reviews the proposed title, project, description, and
   assignee.
6. Only an explicit confirmation request can create the task.
7. Project and assignee permissions are checked again during
   confirmation.
8. The preview state is changed conditionally so a duplicate
   confirmation does not create another task.
The LLM does not directly execute task creation.
Testing
Existing manual test scripts
The repository includes manual scripts under tests/:
- tests/test_chat_manual.py --- exercises a chat question and prints
  the answer and source metadata.
- tests/test_retrieval_manual.py --- exercises retrieval for demo
  users and asserts that each returned chunk belongs to an accessible
  project.
Run a manual script from the project root:
python tests/test_retrieval_manual.py
The chat manual script may invoke the live model and vector database:
python tests/test_chat_manual.py
pytest
Install test dependencies:
python -m pip install pytest httpx
Run:
python -m pytest -q
Manual helper functions should not be named with the test_ prefix
unless they are actual pytest tests, otherwise pytest may attempt to
collect their parameters as fixtures.

