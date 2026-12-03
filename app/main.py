from fastapi import FastAPI
from app.schemas import (
    PasswordRequest, PasswordResponse,
    PasswordCheckRequest, PasswordCheckResponse
)
from app.generator import generate_password
from app.checker import check_password

app = FastAPI(
    title="Secure Password Generator API",
    description="API для генерации криптографически стойких паролей и проверки их надежности",
    version="1.0.0"
)


@app.post("/generate", response_model=PasswordResponse, tags=["Generator"])
def generate(params: PasswordRequest):
    """Генерирует новый безопасный пароль."""
    return generate_password(params)


@app.post("/check", response_model=PasswordCheckResponse, tags=["Checker"])
def check(params: PasswordCheckRequest):
    """Проверяет стойкость переданного пароля."""
    return check_password(params)


@app.get("/", tags=["Status"])
def root():
    return {"status": "API is running"}
