from pydantic import BaseModel, Field
from typing import Optional


class PasswordRequest(BaseModel):
    length: int = Field(..., ge=8, le=128, description="Длина пароля (от 8 до 128)")
    include_uppercase: bool = Field(True, description="Заглавные буквы (A-Z)")
    include_lowercase: bool = Field(True, description="Строчные буквы (a-z)")
    include_digits: bool = Field(True, description="Цифры (0-9)")
    include_symbols: bool = Field(False, description="Спецсимволы (!@#$...)")


class PasswordResponse(BaseModel):
    password: str
    length: int
    strength_score: int
    crack_time_display: str


class PasswordCheckRequest(BaseModel):
    password: str = Field(..., min_length=1, description="Пароль для проверки")


class PasswordCheckResponse(BaseModel):
    strength_score: int
    crack_time_display: str
    feedback: Optional[str] = None
