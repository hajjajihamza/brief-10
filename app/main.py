from fastapi import FastAPI

from app.modules.roles.router import router as role_router
from app.modules.users.router import router as user_router
from app.modules.users.router import auth_router
from app.modules.comptes.router import router as compte_router
from app.modules.transactions.router import router as transaction_router
from app.modules.affectations.router import router as affectation_router
from app.core.exception_handlers import app_exception_handler
from app.core.exceptions import AppException

app = FastAPI(
    title="Digital Banking Management System",
    description="Banking Management REST API",
    version="1.0.0"
)

# Exception Handlers
app.add_exception_handler(
    AppException,
    app_exception_handler
)

app.include_router(role_router)
app.include_router(user_router)
app.include_router(compte_router)
app.include_router(transaction_router)
app.include_router(affectation_router)
app.include_router(auth_router)

@app.get("/")
def root():
    return {"message": "Digital Banking API is running"}
