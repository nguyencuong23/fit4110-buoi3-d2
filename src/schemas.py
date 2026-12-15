from pydantic import BaseModel, ConfigDict, EmailStr, Field


class BorrowerInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    student_code: str = Field(min_length=1)
    full_name: str = Field(min_length=1)
    class_name: str = Field(min_length=1)
    email: EmailStr


class Borrower(BorrowerInput):
    id: int


class BorrowerSummary(BaseModel):
    id: int
    full_name: str


class ApiError(BaseModel):
    error: str
    code: str
    message: str
    requestId: str
