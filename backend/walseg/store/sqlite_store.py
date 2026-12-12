"""连接管理与迁移。

walseg-15 第二目标：高频混列视图刷新压测下，若每个查询都新建/关闭 SQLite
连接，连接抖动与文件锁争用会把分列可读耗时顶出值班预算。改为线程内持久连接
复用（check_same_thread 保持 True 的等价约束：连接只在所属线程取用），
配合 WAL 与 busy_timeout，读多写少的看板路径不再反复建连。
"""

from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from walseg.store.schema import SCHEMA_SQL


class SqliteStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._local = threading.local()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, check_same_thread=True, timeout=10.0)
        conn.row_factory = sqlite3.Row
        # 写锁争用排队等待而不是直接抛 database is locked 把请求打成 500。
        conn.execute("PRAGMA busy_timeout=10000")
        return conn

    def _thread_conn(self) -> sqlite3.Connection:
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = self._connect()
            self._local.conn = conn
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)
            conn.commit()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        conn = self._thread_conn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    def execute(self, sql: str, params: tuple = ()) -> None:
        with self.connection() as conn:
            conn.execute(sql, params)

    def fetchone(self, sql: str, params: tuple = ()) -> sqlite3.Row | None:
        with self.connection() as conn:
            cur = conn.execute(sql, params)
            return cur.fetchone()

    def fetchall(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self.connection() as conn:
            cur = conn.execute(sql, params)
            return list(cur.fetchall())
