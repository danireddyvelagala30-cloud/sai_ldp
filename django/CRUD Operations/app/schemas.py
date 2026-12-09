from pydantic import BaseModel, Field


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=120, examples=["Learn FastAPI"])
    description: str | None = Field(
        default=None,
        max_length=500,
        examples=["Build a real-time CRUD API with WebSockets"],
    )
    completed: bool = Field(default=False, examples=[False])


class TaskCreate(TaskBase):
    pass


class TaskUpdate(TaskBase):
    pass


class TaskPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    completed: bool | None = None


class TaskResponse(TaskBase):
    id: int
    created_at: str
    updated_at: str


class DeleteResponse(BaseModel):
    message: str
    id: int
