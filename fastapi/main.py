import anyio
from contextlib import asynccontextmanager

import time
from datetime import datetime

from fastapi import FastAPI, Path, Query, Body, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from sqlalchemy import select, or_

from connection import get_session
from model import Post


# 게시물 응답 데이터 형식
class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime

@asynccontextmanager
async def lifespan(_):
    # 서버가 시작하자마자 해야될 작업
    limiter = anyio.to_thread.current_default_thread_limiter()
    limiter.total_tokens = 200
    yield
    # 서버가 종료되기 직전에 해야될 작업

app = FastAPI(title="My Blog", lifespan=lifespan)

@app.get(
    "/posts",
    summary="전체 게시물 조회 API",
    response_model=list[PostResponse],
)
def get_posts_handler(
    session = Depends(get_session),
):
    stmt = select(Post)
    result = session.execute(stmt)
    posts = result.scalars().all()
    return posts

@app.get(
    "/posts/search",
    summary="게시물 검색 API",
    response_model=list[PostResponse],
)
def search_post_handler(
    q: str = Query(min_length=2),
    session = Depends(get_session),
):
    stmt = select(Post).where(
        or_(
            Post.title.contains(q),
            Post.content.contains(q),
        )
    )
    result = session.execute(stmt)
    posts = result.scalars().all()
    return posts

@app.get(
    "/posts/{post_id}",
    summary="상세 게시물 조회 API",
    response_model=PostResponse,
)
def get_post_handler(
    post_id: int = Path(ge=1),
    session = Depends(get_session),
):
    stmt = select(Post).where(Post.id == post_id)
    result = session.execute(stmt)
    post: Post | None = result.scalar()
    if post is None:
        raise HTTPException(
            status_code=404, 
            detail="존재하지 않는 게시물입니다."
        )
    return post

# 게시물 생성 데이터 형식
class CreatePostRequest(BaseModel):
    title: str = Field(examples=["Python"])
    content: str = Field(examples=["Python 배우기"])

def send_email(email_list):
    for email in email_list:
        time.sleep(3)
        print(f"{email}에게 새로운 이메일이 전송되었습니다.")

@app.post(
    "/posts",
    summary="새로운 게시물 생성 API",
    response_model=PostResponse,
    status_code=201,
)
def create_new_post_handler(
    body: CreatePostRequest,
    background_tasks: BackgroundTasks,
    session = Depends(get_session),
):
    new_post = Post(title=body.title, content=body.content)
    session.add(new_post)
    session.commit()

    background_tasks.add_task(
        send_email, ["alex@e.com", "bob@e.com", "chris@e.com"]
    )
    return new_post

class UpdatePostRequest(BaseModel):
    title: str | None = None
    content: str | None = None

@app.patch(
    "/posts/{post_id}",
    summary="게시물 수정 API",
    response_model=PostResponse
)
def update_post_handler(
    post_id: int = Path(ge=1),
    body: UpdatePostRequest = Body(),
    session = Depends(get_session),
):
    stmt = select(Post).where(Post.id == post_id)
    result = session.execute(stmt)
    post = result.scalar()
    if post is None:
        raise HTTPException(
            status_code=404, 
            detail="존재하지 않는 게시물입니다."
        )

    if body.title is not None:
        post.title = body.title
    if body.content is not None:
        post.content = body.content

    session.commit()
    return post
        

@app.delete(
    "/posts/{post_id}",
    summary="게시물 삭제 API",
    response_model=None,
    status_code=204,
)
def delete_post_handler(
    post_id: int = Path(ge=1),
    session = Depends(get_session),
):
    stmt = select(Post).where(Post.id == post_id)
    result = session.execute(stmt)
    post = result.scalar()
    if post is None:
        raise HTTPException(
            status_code=404, 
            detail="존재하지 않는 게시물입니다."
        )
    session.delete(post)
    session.commit()
