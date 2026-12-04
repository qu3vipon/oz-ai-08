# FastAPI -> SQLAlchemy -> Database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


# 데이터베이스의 주소
DATABASE_URL = "sqlite:///./app.db"

# 엔진: 데이터베이스를 조작하기 위한 연결 관리하는 객체
# echo=True: SQLAlchemy가 발생 시키는 SQL를 로그로 출력
engine = create_engine(DATABASE_URL, echo=True)

# 세션 팩토리: 세션을 만들어내는 클래스
# 세션: 데이터베이스에 요구하는 하나의 작업 단위
SessionFactory = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)

# 데이터베이스 세션 관리(생성/삭제) 함수
def get_session():
    with SessionFactory() as session:
        yield session
