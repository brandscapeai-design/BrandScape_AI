from __future__ import annotations

from datetime import datetime
from typing import Any

from database.db import get_connection, init_database


def init_prompt_database() -> None:
    init_database()
    connection = get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS project_prompts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            creative_direction TEXT NOT NULL DEFAULT '',
            main_prompt TEXT NOT NULL,
            prohibition_prompt TEXT NOT NULL DEFAULT '',
            prompt_source TEXT NOT NULL DEFAULT 'smart_engine',
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
        )
        """
    )
    connection.commit()
    connection.close()


def save_project_prompt(project_id: int, creative_direction: str, main_prompt: str, prohibition_prompt: str, prompt_source: str = "smart_engine") -> int:
    init_prompt_database()
    connection = get_connection()
    cursor = connection.execute(
        """
        INSERT INTO project_prompts (
            project_id, creative_direction, main_prompt,
            prohibition_prompt, prompt_source, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            project_id,
            creative_direction.strip(),
            main_prompt.strip(),
            prohibition_prompt.strip(),
            prompt_source,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    prompt_id = int(cursor.lastrowid)
    connection.commit()
    connection.close()
    return prompt_id


def get_prompts_by_project_id(project_id: int) -> list[dict[str, Any]]:
    init_prompt_database()
    connection = get_connection()
    rows = connection.execute(
        "SELECT * FROM project_prompts WHERE project_id = ? ORDER BY id DESC",
        (project_id,),
    ).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def get_latest_prompt_by_project_id(project_id: int) -> dict[str, Any] | None:
    init_prompt_database()
    connection = get_connection()
    row = connection.execute(
        "SELECT * FROM project_prompts WHERE project_id = ? ORDER BY id DESC LIMIT 1",
        (project_id,),
    ).fetchone()
    connection.close()
    return dict(row) if row else None


def delete_prompt(prompt_id: int) -> bool:
    connection = get_connection()
    cursor = connection.execute("DELETE FROM project_prompts WHERE id = ?", (prompt_id,))
    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()
    return deleted
