from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "database" / "brandscape.db"


def get_database_path() -> Path:
    override = os.getenv("BRANDSCAPE_DB_PATH")
    return Path(override).expanduser().resolve() if override else DEFAULT_DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    database_path = get_database_path()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _table_columns(cursor: sqlite3.Cursor, table_name: str) -> set[str]:
    return {row[1] for row in cursor.execute(f"PRAGMA table_info({table_name})").fetchall()}


def _add_column_if_missing(cursor: sqlite3.Cursor, table_name: str, column_name: str, definition: str) -> None:
    if column_name not in _table_columns(cursor, table_name):
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")


def init_database() -> None:
    """Create and safely migrate the project table without deleting existing data."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            industry TEXT NOT NULL,
            company_description TEXT NOT NULL DEFAULT '',
            company_offer TEXT NOT NULL DEFAULT '',
            company_advantage TEXT NOT NULL DEFAULT '',
            audience_perception TEXT NOT NULL DEFAULT '',
            target_audience TEXT NOT NULL DEFAULT '',
            design_type TEXT NOT NULL,
            design_goal TEXT NOT NULL DEFAULT '',
            brand_personality TEXT NOT NULL DEFAULT '[]',
            visual_style TEXT NOT NULL,
            primary_color TEXT NOT NULL DEFAULT '#6C4CF1',
            secondary_color TEXT NOT NULL DEFAULT '#F2C94C',
            accent_color TEXT NOT NULL DEFAULT '#22D3EE',
            text_position TEXT NOT NULL DEFAULT 'flexible',
            required_elements TEXT NOT NULL DEFAULT '',
            forbidden_elements TEXT NOT NULL DEFAULT '',
            additional_notes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL DEFAULT ''
        )
        """
    )

    migrations = {
        "company_description": "TEXT NOT NULL DEFAULT ''",
        "company_offer": "TEXT NOT NULL DEFAULT ''",
        "company_advantage": "TEXT NOT NULL DEFAULT ''",
        "audience_perception": "TEXT NOT NULL DEFAULT ''",
        "target_audience": "TEXT NOT NULL DEFAULT ''",
        "design_goal": "TEXT NOT NULL DEFAULT ''",
        "brand_personality": "TEXT NOT NULL DEFAULT '[]'",
        "primary_color": "TEXT NOT NULL DEFAULT '#6C4CF1'",
        "secondary_color": "TEXT NOT NULL DEFAULT '#F2C94C'",
        "accent_color": "TEXT NOT NULL DEFAULT '#22D3EE'",
        "text_position": "TEXT NOT NULL DEFAULT 'flexible'",
        "required_elements": "TEXT NOT NULL DEFAULT ''",
        "forbidden_elements": "TEXT NOT NULL DEFAULT ''",
        "additional_notes": "TEXT NOT NULL DEFAULT ''",
        "updated_at": "TEXT NOT NULL DEFAULT ''",
    }
    for name, definition in migrations.items():
        _add_column_if_missing(cursor, "projects", name, definition)

    # Preserve legacy projects by using the old combined description as the offer field.
    cursor.execute(
        """
        UPDATE projects
        SET company_offer = company_description
        WHERE TRIM(COALESCE(company_offer, '')) = ''
          AND TRIM(COALESCE(company_description, '')) <> ''
        """
    )
    cursor.execute(
        """
        UPDATE projects
        SET updated_at = created_at
        WHERE TRIM(COALESCE(updated_at, '')) = ''
        """
    )

    connection.commit()
    connection.close()


def _serialize_personality(value: Any) -> str:
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                value = parsed
            else:
                value = [value]
        except json.JSONDecodeError:
            value = [value] if value.strip() else []
    return json.dumps(value or [], ensure_ascii=False)


def _deserialize_project(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    project = dict(row)
    raw = project.get("brand_personality", "[]")
    try:
        personalities = json.loads(raw) if isinstance(raw, str) else raw
    except (json.JSONDecodeError, TypeError):
        personalities = [raw] if raw else []
    project["brand_personality"] = personalities if isinstance(personalities, list) else []
    return project


def save_project(project_data: dict[str, Any]) -> int:
    init_database()
    connection = get_connection()
    cursor = connection.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    company_offer = project_data.get("company_offer", "").strip()

    cursor.execute(
        """
        INSERT INTO projects (
            company_name, industry, company_description, company_offer,
            company_advantage, audience_perception, target_audience,
            design_type, design_goal, brand_personality, visual_style,
            primary_color, secondary_color, accent_color, text_position,
            required_elements, forbidden_elements, additional_notes,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            project_data["company_name"].strip(),
            project_data["industry"],
            company_offer,
            company_offer,
            project_data.get("company_advantage", "").strip(),
            project_data.get("audience_perception", "").strip(),
            project_data.get("target_audience", "").strip(),
            project_data["design_type"],
            project_data.get("design_goal", "").strip(),
            _serialize_personality(project_data.get("brand_personality", [])),
            project_data["visual_style"],
            project_data.get("primary_color", "#6C4CF1"),
            project_data.get("secondary_color", "#F2C94C"),
            project_data.get("accent_color", "#22D3EE"),
            project_data.get("text_position", "flexible"),
            project_data.get("required_elements", "").strip(),
            project_data.get("forbidden_elements", "").strip(),
            project_data.get("additional_notes", "").strip(),
            now,
            now,
        ),
    )
    project_id = int(cursor.lastrowid)
    connection.commit()
    connection.close()
    return project_id


def get_all_projects() -> list[dict[str, Any]]:
    init_database()
    connection = get_connection()
    rows = connection.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    connection.close()
    return [_deserialize_project(row) for row in rows if row is not None]


def get_project_by_id(project_id: int) -> dict[str, Any] | None:
    init_database()
    connection = get_connection()
    row = connection.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    connection.close()
    return _deserialize_project(row)


def update_project(project_id: int, project_data: dict[str, Any]) -> bool:
    init_database()
    connection = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    company_offer = project_data.get("company_offer", "").strip()
    cursor = connection.execute(
        """
        UPDATE projects SET
            company_name = ?, industry = ?, company_description = ?, company_offer = ?,
            company_advantage = ?, audience_perception = ?, target_audience = ?,
            design_type = ?, design_goal = ?, brand_personality = ?, visual_style = ?,
            primary_color = ?, secondary_color = ?, accent_color = ?, text_position = ?,
            required_elements = ?, forbidden_elements = ?, additional_notes = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            project_data["company_name"].strip(),
            project_data["industry"],
            company_offer,
            company_offer,
            project_data.get("company_advantage", "").strip(),
            project_data.get("audience_perception", "").strip(),
            project_data.get("target_audience", "").strip(),
            project_data["design_type"],
            project_data.get("design_goal", "").strip(),
            _serialize_personality(project_data.get("brand_personality", [])),
            project_data["visual_style"],
            project_data.get("primary_color", "#6C4CF1"),
            project_data.get("secondary_color", "#F2C94C"),
            project_data.get("accent_color", "#22D3EE"),
            project_data.get("text_position", "flexible"),
            project_data.get("required_elements", "").strip(),
            project_data.get("forbidden_elements", "").strip(),
            project_data.get("additional_notes", "").strip(),
            now,
            project_id,
        ),
    )
    connection.commit()
    changed = cursor.rowcount > 0
    connection.close()
    return changed


def delete_project(project_id: int) -> bool:
    connection = get_connection()
    # Explicit cleanup keeps old databases consistent even if their tables predate foreign keys.
    connection.execute("DELETE FROM generated_images WHERE project_id = ?", (project_id,))
    connection.execute("DELETE FROM project_prompts WHERE project_id = ?", (project_id,))
    cursor = connection.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()
    return deleted
