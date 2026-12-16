from fastapi import FastAPI

from app.modules.roles.router import router as role_router
from app.modules.users.router import router as user_router

app = FastAPI(
    title="Digital Banking Management System",
    description="Banking Management REST API",
    version="1.0.0"
)

app.include_router(role_router)
app.include_router(user_router)

@app.get("/")
def root():
    return {"message": "Digital Banking API is running"}