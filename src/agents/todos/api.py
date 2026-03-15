from __future__ import annotations

from typing import Any

import httpx

from src.agents.todos.dtos import (
    DeleteTodoResponseDTO,
    RandomTodoResponseDTO,
    TodoItemDTO,
    TodoListResponseDTO,
)


class TodoApiServiceError(Exception):
    pass


class TodoApiService:
    def __init__(self, base_url: str = "https://dummyjson.com", timeout_seconds: int = 20):
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds

    def _request(
        self,
        method: str,
        path: str,
        json_payload: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        try:
            with httpx.Client(base_url=self.base_url, timeout=self.timeout_seconds) as client:
                response = client.request(method=method, url=path, json=json_payload, params=params)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as exc:
            raise TodoApiServiceError(
                f"DummyJSON request failed with status {exc.response.status_code}: {exc.response.text}"
            ) from exc
        except httpx.HTTPError as exc:
            raise TodoApiServiceError(f"Failed to call DummyJSON API: {exc}") from exc

    def list_todos(self, limit: int = 30, skip: int = 0) -> TodoListResponseDTO:
        data = self._request("GET", "/todos", params={"limit": limit, "skip": skip})
        return TodoListResponseDTO.model_validate(data)

    def get_todo(self, todo_id: int) -> TodoItemDTO:
        data = self._request("GET", f"/todos/{todo_id}")
        return TodoItemDTO.model_validate(data)

    def get_random_todos(self, count: int = 1) -> RandomTodoResponseDTO:
        path = "/todos/random" if count == 1 else f"/todos/random/{count}"
        data = self._request("GET", path)
        items = data if isinstance(data, list) else [data]
        todos = [TodoItemDTO.model_validate(item) for item in items]
        return RandomTodoResponseDTO(todos=todos, count=len(todos))

    def get_todos_by_user(self, user_id: int) -> TodoListResponseDTO:
        data = self._request("GET", f"/todos/user/{user_id}")
        return TodoListResponseDTO.model_validate(data)

    def create_todo(self, todo: str, user_id: int, completed: bool = False) -> TodoItemDTO:
        payload = {"todo": todo, "userId": user_id, "completed": completed}
        data = self._request("POST", "/todos/add", json_payload=payload)
        return TodoItemDTO.model_validate(data)

    def update_todo(
        self,
        todo_id: int,
        todo: str | None = None,
        completed: bool | None = None,
        user_id: int | None = None,
    ) -> TodoItemDTO:
        payload = {"todo": todo, "completed": completed, "userId": user_id}
        update_data = {key: value for key, value in payload.items() if value is not None}
        data = self._request("PUT", f"/todos/{todo_id}", json_payload=update_data)
        return TodoItemDTO.model_validate(data)

    def delete_todo(self, todo_id: int) -> DeleteTodoResponseDTO:
        data = self._request("DELETE", f"/todos/{todo_id}")
        return DeleteTodoResponseDTO.model_validate(data)
