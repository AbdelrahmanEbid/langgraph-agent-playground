from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TodoItemDTO(BaseModel):
    id: int
    todo: str
    completed: bool
    userId: int


class TodoListResponseDTO(BaseModel):
    todos: list[TodoItemDTO]
    total: int
    skip: int
    limit: int


class RandomTodoResponseDTO(BaseModel):
    todos: list[TodoItemDTO]
    count: int


class ListTodosRequestDTO(BaseModel):
    limit: int = Field(default=30, ge=0, description="Maximum number of todos to return. Use 0 to request all items.")
    skip: int = Field(default=0, ge=0, description="Number of todos to skip for pagination.")


class GetTodoRequestDTO(BaseModel):
    id: int = Field(..., ge=1, description="ID of the todo to retrieve")


class RandomTodoRequestDTO(BaseModel):
    count: int = Field(default=1, ge=1, le=10, description="How many random todos to retrieve. Maximum is 10.")


class UserTodosRequestDTO(BaseModel):
    userId: int = Field(..., ge=1, description="User id whose todos should be retrieved")


class CreateTodoRequestDTO(BaseModel):
    todo: str = Field(..., min_length=1, description="The todo text to create")
    completed: bool = Field(default=False, description="Initial completion status")
    userId: int = Field(..., ge=1, description="Owner user id")


class UpdateTodoRequestDTO(BaseModel):
    id: int = Field(..., ge=1, description="ID of the todo to update")
    todo: Optional[str] = Field(default=None, min_length=1, description="Updated todo text")
    completed: Optional[bool] = Field(default=None, description="Updated completion status")
    userId: Optional[int] = Field(default=None, ge=1, description="Updated owner user id")


class DeleteTodoRequestDTO(BaseModel):
    id: int = Field(..., ge=1, description="ID of the todo to delete")


class DeleteTodoResponseDTO(BaseModel):
    id: int
    todo: str
    completed: bool
    userId: int
    isDeleted: bool = False
    deletedOn: Optional[datetime] = None
