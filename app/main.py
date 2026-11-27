
from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.core.dependencies import get_current_user
from app.models import User
from fastapi import Depends
from app.api.projects import router as projects_router
from app.api.chat import router as chat_router
from app.api.action_previews import router as action_previews_router

# Create FastAPI application
app = FastAPI(
    title="Comzent AI Assistant",
    description="Permission-aware AI assistant",
    version="1.0.0"
)


# Register routers
app.include_router(auth_router)


@app.get("/")
def root():
    return {
        "message": "Comzent AI Assistant API is running"
    }


@app.get("/auth/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role,
        "organization_id": current_user.organization_id
    }

app.include_router(projects_router)
app.include_router(chat_router)
app.include_router(action_previews_router)