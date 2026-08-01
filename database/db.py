import sqlite3
import json

from datetime import datetime
from pathlib import Path


# مسار مجلد المشروع الرئيسي
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# مكان ملف قاعدة البيانات
DATABASE_PATH = PROJECT_ROOT / "database" / "brandscape.db"


def get_connection():
    """
    إنشاء اتصال بقاعدة البيانات.
    """
    connection = sqlite3.connect(DATABASE_PATH)

    # يسمح بقراءة الأعمدة باستخدام أسمائها
    connection.row_factory = sqlite3.Row

    return connection


def init_database():
    """
    إنشاء جدول المشاريع إذا لم يكن موجودًا.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            industry TEXT NOT NULL,
            company_description TEXT NOT NULL,
            target_audience TEXT,
            design_type TEXT NOT NULL,
            design_goal TEXT,
            brand_personality TEXT,
            visual_style TEXT NOT NULL,
            primary_color TEXT,
            secondary_color TEXT,
            text_position TEXT,
            required_elements TEXT,
            forbidden_elements TEXT,
            additional_notes TEXT,
            created_at TEXT NOT NULL
        )
        """
    )

    connection.commit()
    connection.close()


def save_project(project_data):
    """
    حفظ مشروع جديد داخل قاعدة البيانات.
    """
    connection = get_connection()
    cursor = connection.cursor()

    brand_personality = json.dumps(
        project_data.get("brand_personality", []),
        ensure_ascii=False
    )

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO projects (
            company_name,
            industry,
            company_description,
            target_audience,
            design_type,
            design_goal,
            brand_personality,
            visual_style,
            primary_color,
            secondary_color,
            text_position,
            required_elements,
            forbidden_elements,
            additional_notes,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            project_data["company_name"],
            project_data["industry"],
            project_data["company_description"],
            project_data.get("target_audience", ""),
            project_data["design_type"],
            project_data.get("design_goal", ""),
            brand_personality,
            project_data["visual_style"],
            project_data.get("primary_color", ""),
            project_data.get("secondary_color", ""),
            project_data.get("text_position", ""),
            project_data.get("required_elements", ""),
            project_data.get("forbidden_elements", ""),
            project_data.get("additional_notes", ""),
            created_at
        )
    )

    project_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return project_id


def get_all_projects():
    """
    قراءة جميع المشاريع من الأحدث إلى الأقدم.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM projects
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()
    connection.close()

    projects = []

    for row in rows:
        project = dict(row)

        project["brand_personality"] = json.loads(
            project["brand_personality"]
        )

        projects.append(project)

    return projects


def get_project_by_id(project_id):
    """
    قراءة مشروع واحد باستخدام رقمه.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM projects
        WHERE id = ?
        """,
        (project_id,)
    )

    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None

    project = dict(row)

    project["brand_personality"] = json.loads(
        project["brand_personality"]
    )

    return project


def update_project(project_id, project_data):
    """
    تعديل تفاصيل مشروع موجود.
    """
    connection = get_connection()
    cursor = connection.cursor()

    brand_personality = json.dumps(
        project_data.get("brand_personality", []),
        ensure_ascii=False
    )

    cursor.execute(
        """
        UPDATE projects
        SET
            company_name = ?,
            industry = ?,
            company_description = ?,
            target_audience = ?,
            design_type = ?,
            design_goal = ?,
            brand_personality = ?,
            visual_style = ?,
            primary_color = ?,
            secondary_color = ?,
            text_position = ?,
            required_elements = ?,
            forbidden_elements = ?,
            additional_notes = ?
        WHERE id = ?
        """,
        (
            project_data["company_name"],
            project_data["industry"],
            project_data["company_description"],
            project_data.get("target_audience", ""),
            project_data["design_type"],
            project_data.get("design_goal", ""),
            brand_personality,
            project_data["visual_style"],
            project_data.get("primary_color", ""),
            project_data.get("secondary_color", ""),
            project_data.get("text_position", ""),
            project_data.get("required_elements", ""),
            project_data.get("forbidden_elements", ""),
            project_data.get("additional_notes", ""),
            project_id
        )
    )

    updated_rows = cursor.rowcount

    connection.commit()
    connection.close()

    return updated_rows > 0


def delete_project(project_id):
    """
    حذف مشروع من قاعدة البيانات.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM projects
        WHERE id = ?
        """,
        (project_id,)
    )

    deleted_rows = cursor.rowcount

    connection.commit()
    connection.close()

    return deleted_rows > 0


if __name__ == "__main__":
    init_database()

    print(
        "BrandScape database created successfully."
    )

    print(
        "Database path:",
        DATABASE_PATH
    )