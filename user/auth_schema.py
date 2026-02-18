from pydantic import BaseModel

class LoginRequest(BaseModel):
    name: str
    password: str

class RegisterRequest(BaseModel):
    """Схема для запроса регистрации."""
    name: str
    password: str
    is_seller: bool = False  # По умолчанию покупатель

class TokenResponse(BaseModel):
    """Схема для ответа с токеном (упрощённая)."""
    access_token: str
    token_type: str = "bearer"