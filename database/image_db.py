from __future__ import annotations

from datetime import datetime
from typing import Any

from database.db import get_connection, init_database


def init_image_database() -> None:
    init_database()
    connection = get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS generated_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            prompt_id INTEGER NOT NULL,
            model_key TEXT NOT NULL,
            model_id TEXT NOT NULL DEFAULT '',
            model_name TEXT NOT NULL DEFAULT '',
            aspect_ratio TEXT NOT NULL,
            image_path TEXT NOT NULL,
            original_url TEXT,
            width INTEGER,
            height INTEGER,
            content_type TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()


def save_generated_image(
    project_id: int,
    prompt_id: int,
    model_key: str,
    model_id: str,
    model_name: str,
    aspect_ratio: str,
    image_path: str,
    original_url: str | None,
    width: int | None,
    height: int | None,
    content_type: str | None,
) -> int:
    init_image_database()
    connection = get_connection()
    cursor = connection.execute(
        """
        INSERT INTO generated_images (
            project_id, prompt_id, model_key, model_id, model_name,
            aspect_ratio, image_path, original_url, width, height,
            content_type, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            project_id, prompt_id, model_key, model_id, model_name,
            aspect_ratio, image_path, original_url, width, height,
            content_type or "image/png", datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    image_id = int(cursor.lastrowid)
    connection.commit()
    connection.close()
    return image_id


def get_images_by_project_id(project_id: int) -> list[dict[str, Any]]:
    init_image_database()
    connection = get_connection()
    rows = connection.execute(
        "SELECT * FROM generated_images WHERE project_id = ? ORDER BY id DESC",
        (project_id,),
    ).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def get_image_by_id(image_id: int) -> dict[str, Any] | None:
    init_image_database()
    connection = get_connection()
    row = connection.execute("SELECT * FROM generated_images WHERE id = ?", (image_id,)).fetchone()
    connection.close()
    return dict(row) if row else None


def delete_image_record(image_id: int) -> bool:
    connection = get_connection()
    cursor = connection.execute("DELETE FROM generated_images WHERE id = ?", (image_id,))
    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()
    return deleted
