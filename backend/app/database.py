import aiosqlite
import os
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DATABASE_URL", "./data/db.sqlite3")

# Ensure the parent directory exists (important for /tmp on Vercel and first-run locally)
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS cases (
    id                       INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id                  TEXT NOT NULL,
    ops_owner_name           TEXT,
    ops_team_name            TEXT,
    policy_id_or_app_id      TEXT,
    application_or_policy_no TEXT,
    cx_tickets               TEXT DEFAULT '[]',
    insurer_tickets          TEXT DEFAULT '[]',
    ticket_alias             INTEGER,
    uploaded_at              TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_chat_id ON cases(chat_id);
"""


async def get_db():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(CREATE_TABLE_SQL)
        await db.commit()
