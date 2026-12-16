"""初始化数据库：导入全部模型并建表。"""

import app.models  # noqa: F401  确保所有模型注册到 Base.metadata
from app.db.base import Base
from app.db.session import engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
