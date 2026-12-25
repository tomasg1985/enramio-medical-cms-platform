from fastapi import APIRouter


router = APIRouter(
    prefix="/audit_logs",
    tags=["Audit Logs"],
)