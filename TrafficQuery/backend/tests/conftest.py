"""pytest 夹具：临时 MySQL 测试库、Session 与管理员 TestClient。"""

import uuid

import pymysql
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

import app.models  # noqa: F401
from app.core.config import settings
from app.core.deps import get_db
from app.core.security import create_access_token
from app.db.base import Base
from app.main import app
from app.models import User


@pytest.fixture(scope="session")
def test_database_url():
    """在当前 MySQL 实例中创建一次性测试库，整个测试会话结束后删除。"""
    base_url = make_url(settings.database_url)
    database_name = f"traffic_query_test_{uuid.uuid4().hex[:10]}"
    conn = pymysql.connect(
        host=base_url.host,
        port=base_url.port or 3306,
        user=base_url.username,
        password=base_url.password,
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE `{database_name}` "
                "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        yield base_url.set(database=database_name)
        with conn.cursor() as cur:
            cur.execute(f"DROP DATABASE IF EXISTS `{database_name}`")
    finally:
        conn.close()


@pytest.fixture(scope="session")
def test_engine(test_database_url):
    engine = create_engine(test_database_url, pool_pre_ping=True)
    yield engine
    engine.dispose()


@pytest.fixture(autouse=True)
def reset_database(test_engine):
    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)
    yield


@pytest.fixture
def db(test_engine):
    testing_session = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
    session = testing_session()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(test_engine):
    testing_session = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    def override_get_db():
        session = testing_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def admin_headers(db):
    admin = User(
        username="test_admin",
        password_hash="not-used-in-tests",
        role=1,
        status=0,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    token = create_access_token(admin.user_id, admin.role)
    return {"Authorization": f"Bearer {token}"}
