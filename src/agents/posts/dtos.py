from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class PostReactionsDTO(BaseModel):
    likes: Optional[int] = None
    dislikes: Optional[int] = None


class PostItemDTO(BaseModel):
    id: int
    title: Optional[str] = None
    body: Optional[str] = None
    tags: Optional[list[str]] = None
    reactions: Optional[PostReactionsDTO] = None
    views: Optional[int] = None
    userId: Optional[int] = None


class PostListResponseDTO(BaseModel):
    posts: list[PostItemDTO]
    total: int
    skip: int
    limit: int


class PostTagDTO(BaseModel):
    slug: str
    name: str
    url: str


class CommentUserDTO(BaseModel):
    id: int
    username: str
    fullName: str


class PostCommentDTO(BaseModel):
    id: int
    body: str
    postId: int
    likes: int
    user: CommentUserDTO


class PostCommentsResponseDTO(BaseModel):
    comments: list[PostCommentDTO]
    total: int
    skip: int
    limit: int


class ListPostsRequestDTO(BaseModel):
    limit: int = Field(default=30, ge=0, description="Maximum number of posts to return. Use 0 to request all posts.")
    skip: int = Field(default=0, ge=0, description="Number of posts to skip for pagination.")
    select: Optional[str] = Field(
        default=None,
        description="Optional comma-separated fields, e.g. 'title,reactions,userId'.",
    )
    sortBy: Optional[str] = Field(default=None, description="Field name to sort by, e.g. title, id, views")
    order: Optional[Literal["asc", "desc"]] = Field(default=None, description="Sort order: asc or desc")


class GetPostRequestDTO(BaseModel):
    id: int = Field(..., ge=1, description="ID of the post to retrieve")


class SearchPostsRequestDTO(BaseModel):
    query: str = Field(..., min_length=1, description="Search query for posts")
    limit: int = Field(default=30, ge=1, description="Max number of matching posts")
    skip: int = Field(default=0, ge=0, description="How many matches to skip")


class PostsByTagRequestDTO(BaseModel):
    tag: str = Field(..., min_length=1, description="Tag slug used to filter posts")
    limit: int = Field(default=30, ge=1, description="Max number of posts for this tag")
    skip: int = Field(default=0, ge=0, description="How many posts to skip")


class PostsByUserRequestDTO(BaseModel):
    userId: int = Field(..., ge=1, description="User id whose posts should be fetched")
    limit: int = Field(default=30, ge=1, description="Max number of posts for this user")
    skip: int = Field(default=0, ge=0, description="How many posts to skip")


class PostCommentsRequestDTO(BaseModel):
    postId: int = Field(..., ge=1, description="Post id whose comments should be fetched")
    limit: int = Field(default=30, ge=1, description="Max number of comments to return")
    skip: int = Field(default=0, ge=0, description="How many comments to skip")


class CreatePostRequestDTO(BaseModel):
    title: str = Field(..., min_length=1, description="Post title")
    userId: int = Field(..., ge=1, description="Owner user id")
    body: Optional[str] = Field(default=None, description="Post body content")
    tags: Optional[list[str]] = Field(default=None, description="Optional list of post tags")


class UpdatePostRequestDTO(BaseModel):
    id: int = Field(..., ge=1, description="ID of the post to update")
    title: Optional[str] = Field(default=None, min_length=1, description="Updated title")
    body: Optional[str] = Field(default=None, description="Updated body")
    userId: Optional[int] = Field(default=None, ge=1, description="Updated owner user id")
    tags: Optional[list[str]] = Field(default=None, description="Updated list of tags")


class DeletePostRequestDTO(BaseModel):
    id: int = Field(..., ge=1, description="ID of the post to delete")


class DeletePostResponseDTO(BaseModel):
    id: int
    title: Optional[str] = None
    body: Optional[str] = None
    userId: Optional[int] = None
    tags: Optional[list[str]] = None
    reactions: Optional[PostReactionsDTO] = None
    views: Optional[int] = None
    isDeleted: bool = False
    deletedOn: Optional[datetime] = None
