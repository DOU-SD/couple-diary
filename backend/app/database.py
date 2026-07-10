"""
数据库连接配置
使用 SQLAlchemy + psycopg2 连接 PostgreSQL
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# 从环境变量读取数据库连接信息，默认值用于本地开发
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://hermes:hermes123@localhost:5433/couple_diary"
)

# 创建引擎
# - echo=True: 打印所有 SQL（开发时有用，生产环境关掉）
# - pool_size: 连接池大小
engine = create_engine(
    DATABASE_URL,
    echo=False,             # 设为 True 可以看到每条 SQL
    pool_size=10,
    max_overflow=20,
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ORM 模型的基类
Base = declarative_base()


def get_db():
    """
    FastAPI 依赖注入：每个请求获取一个数据库会话，请求结束后自动关闭
    
    用法（在路由中）：
        @router.get("/diaries")
        def get_diaries(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    创建所有表（开发用，生产环境应该用 Alembic 迁移）
    """
    Base.metadata.create_all(bind=engine)
