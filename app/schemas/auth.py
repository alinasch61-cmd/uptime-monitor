from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=5)
    password: str = Field(min_length=8)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RegisterResponse(BaseModel):
    username: str
    id: int
