"""Guarded read-only SQLite Text-to-SQL executor blocking mutations and injection."""

from __future__ import annotations

import re
import sqlite3

from .schemas import SqlExecutionResult, SqlSafetyVerdict

_BLOCKED_KEYWORDS = frozenset({
    "DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "REPLACE",
    "ATTACH", "DETACH", "PRAGMA", "VACUUM", "REINDEX", "TRIGGER", "BEGIN", "COMMIT", "ROLLBACK",
})


class GuardedSQLiteExecutor:
    """Executes only validated read-only SELECT / WITH queries against a SQLite connection."""

    def __init__(self, conn: sqlite3.Connection, max_rows: int = 100) -> None:
        if max_rows < 1:
            raise ValueError("max_rows must be >= 1")
        self._conn = conn
        self.max_rows = max_rows

    @staticmethod
    def validate_sql(sql: str) -> tuple[bool, str | None]:
        cleaned = sql.strip()
        if not cleaned:
            return False, "SQL query must be non-empty"
        if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
            return False, "SQL comments are prohibited in guarded read-only mode"
        without_trailing = cleaned[:-1].strip() if cleaned.endswith(";") else cleaned
        if ";" in without_trailing:
            return False, "Multi-statement SQL queries are prohibited"

        tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", without_trailing.upper())
        if not tokens:
            return False, "SQL query contains no recognizable tokens"
        if tokens[0] not in {"SELECT", "WITH"}:
            return False, f"Only read-only SELECT/WITH queries are allowed (got '{tokens[0]}')"

        for tok in tokens:
            if tok in _BLOCKED_KEYWORDS:
                return False, f"Prohibited keyword '{tok}' detected in read-only mode"
        return True, None

    def execute(self, sql: str) -> SqlExecutionResult:
        allowed, reason = self.validate_sql(sql)
        if not allowed:
            return SqlExecutionResult(verdict=SqlSafetyVerdict.BLOCKED, sql=sql, blocked_reason=reason)

        self._conn.execute("PRAGMA query_only = ON;")
        try:
            cursor = self._conn.execute(sql)
            columns = tuple(desc[0] for desc in (cursor.description or ()))
            rows = tuple(tuple(r) for r in cursor.fetchmany(self.max_rows))
            return SqlExecutionResult(
                verdict=SqlSafetyVerdict.ALLOWED,
                sql=sql,
                columns=columns,
                rows=rows,
            )
        finally:
            self._conn.execute("PRAGMA query_only = OFF;")
