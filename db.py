"""Neon (Postgres) storage for Bend Finder.

Two small tables, namespaced by a workspace name:
  bf_kv    – machine settings, tool library / selection, auto-pick flag
  bf_bends – named saved bends (the whole page state as JSON)

Without a DATABASE_URL the app falls back to an in-memory store (data is lost
when the server restarts) so it can still be tried out locally.
"""
import json
import os

SCHEMA = """
create table if not exists bf_kv (
    workspace  text not null,
    key        text not null,
    value      jsonb not null,
    updated_at timestamptz not null default now(),
    primary key (workspace, key)
);
create table if not exists bf_bends (
    workspace  text not null,
    key        text not null,
    name       text not null,
    at         bigint not null,
    state      jsonb not null,
    primary key (workspace, key)
);
"""


class MemoryStore:
    kind = "memory"

    def __init__(self):
        self.kv, self.bends = {}, {}

    def get_kv(self, ws):
        return dict(self.kv.get(ws, {}))

    def set_kv(self, ws, key, value):
        self.kv.setdefault(ws, {})[key] = value

    def list_bends(self, ws):
        """Light list (key, name, at) – no page content, so it stays fast."""
        rows = sorted(self.bends.get(ws, {}).values(), key=lambda r: -r["at"])
        return [{"key": r["key"], "name": r["name"], "at": r["at"]} for r in rows]

    def get_bend(self, ws, key):
        r = self.bends.get(ws, {}).get(key)
        return dict(r) if r else None

    def save_bend(self, ws, key, name, at, state):
        self.bends.setdefault(ws, {})[key] = {"key": key, "name": name, "at": at, "state": state}

    def delete_bend(self, ws, key):
        self.bends.get(ws, {}).pop(key, None)


class NeonStore:
    kind = "neon"

    def __init__(self, url):
        import threading
        import psycopg
        self._psycopg = psycopg
        self.url = url
        self._lock = threading.Lock()
        self._c = None
        self._run(lambda c: c.execute(SCHEMA))

    def _connect(self):
        return self._psycopg.connect(self.url, autocommit=True, connect_timeout=15)

    def _run(self, fn):
        """Run fn(connection) on one shared connection. Neon drops idle connections (and suspends when idle),
        so if the shared one is dead, connect again once and retry. Reusing it avoids a new TLS + login every click."""
        with self._lock:
            for attempt in (1, 2):
                try:
                    if self._c is None or self._c.closed:
                        self._c = self._connect()
                    return fn(self._c)
                except (self._psycopg.OperationalError, self._psycopg.InterfaceError):
                    try:
                        if self._c is not None:
                            self._c.close()
                    except Exception:
                        pass
                    self._c = None
                    if attempt == 2:
                        raise

    def get_kv(self, ws):
        rows = self._run(lambda c: c.execute("select key, value from bf_kv where workspace=%s", (ws,)).fetchall())
        return {k: v for k, v in rows}

    def set_kv(self, ws, key, value):
        self._run(lambda c: c.execute(
            "insert into bf_kv(workspace,key,value) values (%s,%s,%s::jsonb) "
            "on conflict (workspace,key) do update set value=excluded.value, updated_at=now()",
            (ws, key, json.dumps(value)),
        ))

    def list_bends(self, ws):
        """Light list (key, name, at) – the page content (state) is not sent, it can be large."""
        rows = self._run(lambda c: c.execute(
            "select key,name,at from bf_bends where workspace=%s order by at desc", (ws,)
        ).fetchall())
        return [{"key": k, "name": n, "at": a} for k, n, a in rows]

    def get_bend(self, ws, key):
        row = self._run(lambda c: c.execute(
            "select key,name,at,state from bf_bends where workspace=%s and key=%s", (ws, key)
        ).fetchone())
        return {"key": row[0], "name": row[1], "at": row[2], "state": row[3]} if row else None

    def save_bend(self, ws, key, name, at, state):
        self._run(lambda c: c.execute(
            "insert into bf_bends(workspace,key,name,at,state) values (%s,%s,%s,%s,%s::jsonb) "
            "on conflict (workspace,key) do update set name=excluded.name, at=excluded.at, state=excluded.state",
            (ws, key, name, at, json.dumps(state)),
        ))

    def delete_bend(self, ws, key):
        self._run(lambda c: c.execute("delete from bf_bends where workspace=%s and key=%s", (ws, key)))


def database_url():
    url = os.environ.get("DATABASE_URL")
    if not url:
        try:
            import streamlit as st
            url = st.secrets.get("DATABASE_URL")
        except Exception:
            url = None
    return url


def make_store():
    url = database_url()
    if not url:
        return MemoryStore(), None
    try:
        return NeonStore(url), None
    except Exception as e:  # report, but keep the app usable
        return MemoryStore(), f"Could not connect to Neon: {e}"
