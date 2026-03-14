from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from src.post_dtos import (
    CreatePostRequestDTO,
    DeletePostRequestDTO,
    GetPostRequestDTO,
    ListPostsRequestDTO,
    PostCommentsRequestDTO,
    PostsByTagRequestDTO,
    PostsByUserRequestDTO,
    SearchPostsRequestDTO,
    UpdatePostRequestDTO,
)
from src.services.post_api_service import PostApiService, PostApiServiceError


post_api_service = PostApiService()


@tool(
    args_schema=ListPostsRequestDTO,
    description=(
        "List posts with optional pagination, selected fields, and sorting. "
        "Use when the user asks to browse posts, paginate, or sort posts."
    ),
)
def list_posts(
    limit: int = 30,
    skip: int = 0,
    select: str | None = None,
    sortBy: str | None = None,
    order: str | None = None,
) -> dict[str, Any]:
    payload = ListPostsRequestDTO(limit=limit, skip=skip, select=select, sortBy=sortBy, order=order)
    try:
        data = post_api_service.list_posts(
            limit=payload.limit,
            skip=payload.skip,
            select=payload.select,
            sort_by=payload.sortBy,
            order=payload.order,
        )
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    args_schema=GetPostRequestDTO,
    description="Get a single post by id. Use this when the user asks for details of one specific post.",
)
def get_post(id: int) -> dict[str, Any]:
    payload = GetPostRequestDTO(id=id)
    try:
        data = post_api_service.get_post(post_id=payload.id)
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    args_schema=SearchPostsRequestDTO,
    description="Search posts by text query. Use when the user asks to find posts matching keywords.",
)
def search_posts(query: str, limit: int = 30, skip: int = 0) -> dict[str, Any]:
    payload = SearchPostsRequestDTO(query=query, limit=limit, skip=skip)
    try:
        data = post_api_service.search_posts(query=payload.query, limit=payload.limit, skip=payload.skip)
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    description="Get all post tags metadata (slug, name, url). Use when user asks for available post tags details.",
)
def get_posts_tags() -> dict[str, Any]:
    try:
        tags = post_api_service.get_posts_tags()
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return {"tags": [tag.model_dump() for tag in tags], "count": len(tags)}


@tool(
    description="Get all post tag slugs as plain strings. Use when user asks for tag list only.",
)
def get_posts_tag_list() -> dict[str, Any]:
    try:
        tags = post_api_service.get_posts_tag_list()
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return {"tags": tags, "count": len(tags)}


@tool(
    args_schema=PostsByTagRequestDTO,
    description="Get posts by tag slug. Use when user asks for posts under a specific tag.",
)
def get_posts_by_tag(tag: str, limit: int = 30, skip: int = 0) -> dict[str, Any]:
    payload = PostsByTagRequestDTO(tag=tag, limit=limit, skip=skip)
    try:
        data = post_api_service.get_posts_by_tag(tag=payload.tag, limit=payload.limit, skip=payload.skip)
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    args_schema=PostsByUserRequestDTO,
    description="Get posts by user id. Use when user asks for all posts created by a specific user.",
)
def get_posts_by_user(userId: int, limit: int = 30, skip: int = 0) -> dict[str, Any]:
    payload = PostsByUserRequestDTO(userId=userId, limit=limit, skip=skip)
    try:
        data = post_api_service.get_posts_by_user(user_id=payload.userId, limit=payload.limit, skip=payload.skip)
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    args_schema=PostCommentsRequestDTO,
    description="Get comments of a post by post id. Use when user asks for comments on a specific post.",
)
def get_post_comments(postId: int, limit: int = 30, skip: int = 0) -> dict[str, Any]:
    payload = PostCommentsRequestDTO(postId=postId, limit=limit, skip=skip)
    try:
        data = post_api_service.get_post_comments(post_id=payload.postId, limit=payload.limit, skip=payload.skip)
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    args_schema=CreatePostRequestDTO,
    description=(
        "Create a new post. Required: title and userId. Optional: body and tags. "
        "Use only when the user explicitly asks to create/add a post."
    ),
)
def create_post(
    title: str,
    userId: int,
    body: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    payload = CreatePostRequestDTO(title=title, userId=userId, body=body, tags=tags)
    try:
        data = post_api_service.create_post(
            title=payload.title,
            user_id=payload.userId,
            body=payload.body,
            tags=payload.tags,
        )
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    args_schema=UpdatePostRequestDTO,
    description=(
        "Update an existing post by id. id is required and at least one of title/body/userId/tags must be provided. "
        "Use only when user explicitly asks to update/edit a post."
    ),
)
def update_post(
    id: int,
    title: str | None = None,
    body: str | None = None,
    userId: int | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    payload = UpdatePostRequestDTO(id=id, title=title, body=body, userId=userId, tags=tags)
    if payload.title is None and payload.body is None and payload.userId is None and payload.tags is None:
        return {
            "error": "No update fields provided. Please include at least one of: title, body, userId, tags."
        }

    try:
        data = post_api_service.update_post(
            post_id=payload.id,
            title=payload.title,
            body=payload.body,
            user_id=payload.userId,
            tags=payload.tags,
        )
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump()


@tool(
    args_schema=DeletePostRequestDTO,
    description="Delete a post by id. Use only when user explicitly asks to remove/delete a post.",
)
def delete_post(id: int) -> dict[str, Any]:
    payload = DeletePostRequestDTO(id=id)
    try:
        data = post_api_service.delete_post(post_id=payload.id)
    except PostApiServiceError as exc:
        return {"error": str(exc)}
    return data.model_dump(mode="json")


POST_TOOLS = [
    list_posts,
    get_post,
    search_posts,
    get_posts_tags,
    get_posts_tag_list,
    get_posts_by_tag,
    get_posts_by_user,
    get_post_comments,
    create_post,
    update_post,
    delete_post,
]
