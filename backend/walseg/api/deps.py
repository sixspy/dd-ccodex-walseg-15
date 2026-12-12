"""依赖注入。"""

from __future__ import annotations

import threading

from fastapi import Cookie, HTTPException

from walseg.security.auth import AuthService
from walseg.settings import SESSION_COOKIE
from walseg.store.bootstrap import ensure_seeded
from walseg.store.sqlite_store import SqliteStore
from walseg.settings import db_path

_stores: dict[str, SqliteStore] = {}
_store_lock = threading.Lock()


def get_store() -> SqliteStore:
    # 按 WALSEG_DB 路径缓存：测试用 monkeypatch 切换临时库时必须解析到新库，
    # 生产环境路径恒定，仍保持单例；建库灌种全程持锁，杜绝并发双初始化。
    path = str(db_path())
    existing = _stores.get(path)
    if existing is not None:
        return existing
    with _store_lock:
        store = _stores.get(path)
        if store is None:
            store = SqliteStore(db_path())
            ensure_seeded(store)
            _stores[path] = store
        return store


def get_auth() -> AuthService:
    return AuthService(get_store())


def require_operator(token: str | None = Cookie(default=None, alias=SESSION_COOKIE)) -> dict:
    profile = get_auth().resolve(token)
    if profile is None:
        raise HTTPException(status_code=401, detail="未登录或会话失效")
    return profile
