from datetime import datetime

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=2, max_length=120)


class LoginResponse(BaseModel):
    username: str
    token: str


class NoteCreate(BaseModel):
    title: str = Field(default="Untitled note", max_length=200)
    content: str = Field(min_length=20)
    owner: str = Field(default="demo", max_length=120)


class NoteRead(BaseModel):
    id: int
    owner: str
    title: str
    content: str
    summary: str
    created_at: datetime

    model_config = {"from_attributes": True}


class NoteList(BaseModel):
    notes: list[NoteRead]

