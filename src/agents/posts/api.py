from __future__ import annotations

from typing import Any

import httpx

from src.agents.posts.dtos import (
    DeletePostResponseDTO,
    PostCommentsResponseDTO,
    PostItemDTO,
    PostListResponseDTO,
    PostTagDTO,
)


class PostApiServiceError(Exception):
    pass


class PostApiService:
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
            raise PostApiServiceError(
                f"DummyJSON posts request failed with status {exc.response.status_code}: {exc.response.text}"
            ) from exc
        except httpx.HTTPError as exc:
            raise PostApiServiceError(f"Failed to call DummyJSON posts API: {exc}") from exc

    def list_posts(
        self,
        limit: int = 30,
        skip: int = 0,
        select: str | None = None,
        sort_by: str | None = None,
        order: str | None = None,
    ) -> PostListResponseDTO:
        params: dict[str, Any] = {"limit": limit, "skip": skip}
        if select:
            params["select"] = select
        if sort_by:
            params["sortBy"] = sort_by
        if order:
            params["order"] = order
        data = self._request("GET", "/posts", params=params)
        return PostListResponseDTO.model_validate(data)

    def get_post(self, post_id: int) -> PostItemDTO:
        data = self._request("GET", f"/posts/{post_id}")
        return PostItemDTO.model_validate(data)

    def search_posts(self, query: str, limit: int = 30, skip: int = 0) -> PostListResponseDTO:
        data = self._request("GET", "/posts/search", params={"q": query, "limit": limit, "skip": skip})
        return PostListResponseDTO.model_validate(data)

    def get_posts_tags(self) -> list[PostTagDTO]:
        data = self._request("GET", "/posts/tags")
        return [PostTagDTO.model_validate(item) for item in data]

    def get_posts_tag_list(self) -> list[str]:
        data = self._request("GET", "/posts/tag-list")
        return [str(item) for item in data]

    def get_posts_by_tag(self, tag: str, limit: int = 30, skip: int = 0) -> PostListResponseDTO:
        data = self._request("GET", f"/posts/tag/{tag}", params={"limit": limit, "skip": skip})
        return PostListResponseDTO.model_validate(data)

    def get_posts_by_user(self, user_id: int, limit: int = 30, skip: int = 0) -> PostListResponseDTO:
        data = self._request("GET", f"/posts/user/{user_id}", params={"limit": limit, "skip": skip})
        return PostListResponseDTO.model_validate(data)

    def get_post_comments(self, post_id: int, limit: int = 30, skip: int = 0) -> PostCommentsResponseDTO:
        data = self._request("GET", f"/posts/{post_id}/comments", params={"limit": limit, "skip": skip})
        return PostCommentsResponseDTO.model_validate(data)

    def create_post(
        self,
        title: str,
        user_id: int,
        body: str | None = None,
        tags: list[str] | None = None,
    ) -> PostItemDTO:
        payload: dict[str, Any] = {"title": title, "userId": user_id}
        if body is not None:
            payload["body"] = body
        if tags is not None:
            payload["tags"] = tags
        data = self._request("POST", "/posts/add", json_payload=payload)
        return PostItemDTO.model_validate(data)

    def update_post(
        self,
        post_id: int,
        title: str | None = None,
        body: str | None = None,
        user_id: int | None = None,
        tags: list[str] | None = None,
    ) -> PostItemDTO:
        payload: dict[str, Any] = {}
        if title is not None:
            payload["title"] = title
        if body is not None:
            payload["body"] = body
        if user_id is not None:
            payload["userId"] = user_id
        if tags is not None:
            payload["tags"] = tags
        data = self._request("PUT", f"/posts/{post_id}", json_payload=payload)
        return PostItemDTO.model_validate(data)

    def delete_post(self, post_id: int) -> DeletePostResponseDTO:
        data = self._request("DELETE", f"/posts/{post_id}")
        return DeletePostResponseDTO.model_validate(data)
