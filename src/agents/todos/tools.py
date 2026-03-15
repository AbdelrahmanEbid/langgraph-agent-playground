from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from src.agents.todos.dtos import (
    CreateTodoRequestDTO,
    DeleteTodoRequestDTO,
    GetTodoRequestDTO,
    ListTodosRequestDTO,
    RandomTodoRequestDTO,
    UpdateTodoRequestDTO,
    UserTodosRequestDTO,
)
from src.agents.todos.api import TodoApiService, TodoApiServiceError


todo_api_service = TodoApiService()


@tool(
    args_schema=ListTodosRequestDTO,
    description=(
        "List todos from DummyJSON with optional pagination. "
        "Use this when the user asks to show todos, browse todos, or paginate through todos."
    ),
)
def list_todos(limit: int = 30, skip: int = 0) -> dict[str, Any]:
    payload = ListTodosRequestDTO(limit=limit, skip=skip)
    try:
        todos = todo_api_service.list_todos(limit=payload.limit, skip=payload.skip)
    except TodoApiServiceError as exc:
        return {"error": str(exc)}
    return todos.model_dump()


@tool(
    args_schema=GetTodoRequestDTO,
    description=(
        "Get a single todo by id from DummyJSON. "
        "Use this when the user asks to retrieve, inspect, or show one todo item by its id."
    ),
)
def get_todo(id: int) -> dict[str, Any]:
    payload = GetTodoRequestDTO(id=id)
    try:
        todo = todo_api_service.get_todo(todo_id=payload.id)
    except TodoApiServiceError as exc:
        return {"error": str(exc)}
    return todo.model_dump()


@tool(
    args_schema=RandomTodoRequestDTO,
    description=(
        "Get one or more random todos from DummyJSON. "
        "Use this when the user asks for a random todo or a small random sample of todos."
    ),
)
def get_random_todos(count: int = 1) -> dict[str, Any]:
    payload = RandomTodoRequestDTO(count=count)
    try:
        todos = todo_api_service.get_random_todos(count=payload.count)
    except TodoApiServiceError as exc:
        return {"error": str(exc)}
    return todos.model_dump()


@tool(
    args_schema=UserTodosRequestDTO,
    description=(
        "Get all todos for a specific user id from DummyJSON. "
        "Use this when the user asks for todos that belong to a specific user."
    ),
)
def get_todos_by_user(userId: int) -> dict[str, Any]:
    payload = UserTodosRequestDTO(userId=userId)
    try:
        todos = todo_api_service.get_todos_by_user(user_id=payload.userId)
    except TodoApiServiceError as exc:
        return {"error": str(exc)}
    return todos.model_dump()


@tool(
    args_schema=CreateTodoRequestDTO,
    description=(
        "Create a new todo item in DummyJSON. "
        "Use this only when the user explicitly asks to create/add a todo and provides enough details. "
        "Required fields: todo text and userId."
    ),
)
def create_todo(todo: str, userId: int, completed: bool = False) -> dict[str, Any]:
    payload = CreateTodoRequestDTO(todo=todo, userId=userId, completed=completed)
    try:
        created_todo = todo_api_service.create_todo(
            todo=payload.todo,
            user_id=payload.userId,
            completed=payload.completed,
        )
    except TodoApiServiceError as exc:
        return {"error": str(exc)}
    return created_todo.model_dump()


@tool(
    args_schema=UpdateTodoRequestDTO,
    description=(
        "Update an existing todo item by id in DummyJSON. "
        "Use this only when the user asks to edit/update a todo and supplies at least one field to change. "
        "The id is required."
    ),
)
def update_todo(
    id: int,
    todo: str | None = None,
    completed: bool | None = None,
    userId: int | None = None,
) -> dict[str, Any]:
    payload = UpdateTodoRequestDTO(id=id, todo=todo, completed=completed, userId=userId)
    update_data = {k: v for k, v in payload.model_dump().items() if k != "id" and v is not None}
    if not update_data:
        return {
            "error": "No update fields provided. Please include at least one of: todo, completed, userId."
        }

    try:
        updated_todo = todo_api_service.update_todo(
            todo_id=payload.id,
            todo=payload.todo,
            completed=payload.completed,
            user_id=payload.userId,
        )
    except TodoApiServiceError as exc:
        return {"error": str(exc)}
    return updated_todo.model_dump()


@tool(
    args_schema=DeleteTodoRequestDTO,
    description=(
        "Delete a todo item by id in DummyJSON. "
        "Use this only when the user explicitly asks to remove/delete a todo. "
        "The id is required."
    ),
)
def delete_todo(id: int) -> dict[str, Any]:
    payload = DeleteTodoRequestDTO(id=id)
    try:
        deleted_todo = todo_api_service.delete_todo(todo_id=payload.id)
    except TodoApiServiceError as exc:
        return {"error": str(exc)}
    return deleted_todo.model_dump(mode="json")


TODO_TOOLS = [
    list_todos,
    get_todo,
    get_random_todos,
    get_todos_by_user,
    create_todo,
    update_todo,
    delete_todo,
]
