from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    username: str
    password: str

class CreateUserRequest(BaseModel):
    username: str
    password: str
    branch_id: int

class UpdateUser(BaseModel):
    password: str | None = None
    branch_id: int | None = None
    is_active: bool | None = None

class StockChangeRequest(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, strict=True)