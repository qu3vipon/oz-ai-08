from fastapi import FastAPI, Path, Query, Body, HTTPException
from pydantic import BaseModel, Field


posts = [
    {"id": 1, "title": "첫 번째 게시물", "content": "안녕하세요."},
    {"id": 2, "title": "두 번째 게시물", "content": "잘 부탁드립니다."},
]

# 게시물 응답 데이터 형식
class PostResponse(BaseModel):
    id: int
    title: str
    content: str

app = FastAPI(title="My Blog")


@app.get(
    "/posts",
    summary="전체 게시물 조회 API",
    response_model=list[PostResponse],
)
def get_posts_handler():
    return posts

@app.get(
    "/posts/search",
    summary="게시물 검색 API",
    response_model=list[PostResponse],
)
def search_post_handler(
    q: str = Query(min_length=2),
):
    results = []
    for post in posts:
        if q in post["title"] or q in post["content"]:
            results.append(post)
    return results

@app.get(
    "/posts/{post_id}",
    summary="상세 게시물 조회 API",
    response_model=PostResponse,
)
def get_post_handler(
    post_id: int = Path(ge=1),
):
    for post in posts:
        if post["id"] == post_id:
            return post
    
    raise HTTPException(
        status_code=404, 
        detail="존재하지 않는 게시물입니다."
    )

# 게시물 생성 데이터 형식
class CreatePostRequest(BaseModel):
    title: str = Field(examples=["Python"])
    content: str = Field(examples=["Python 배우기"])

@app.post(
    "/posts",
    summary="새로운 게시물 생성 API",
    response_model=PostResponse,
    status_code=201,
)
def create_new_post_handler(
    body: CreatePostRequest
):
    new_post = {
        "id": len(posts) + 1,
        "title": body.title,
        "content": body.content,
        "memo": "API 응답 시에는 빠져야하는 데이터",
    }
    posts.append(new_post)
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
):
    # 1. 수정할 게시물 찾기
    for post in posts:
        if post["id"] == post_id:     
            # 2. 데이터 수정 
            if body.title is not None:
                post["title"] = body.title
            if body.content is not None:
                post["content"] = body.content
            return post

    # 3. 게시물이 존재하지 않으면 404
    raise HTTPException(
        status_code=404, 
        detail="존재하지 않는 게시물입니다."
    )

@app.delete(
    "/posts/{post_id}",
    summary="게시물 삭제 API",
    response_model=None,
    status_code=204,
)
def delete_post_handler(
    post_id: int = Path(ge=1),
):
    for post in posts:
        if post["id"] == post_id:
            posts.remove(post)
            return

    # 존재하지 않으면 404
    raise HTTPException(
        status_code=404, 
        detail="존재하지 않는 게시물입니다."
    )
