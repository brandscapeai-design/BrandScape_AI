from datetime import datetime

from database.db import get_connection


def init_prompt_database():
    """
    إنشاء جدول البرومبتات إذا لم يكن موجودًا.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS project_prompts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            creative_direction TEXT NOT NULL,
            main_prompt TEXT NOT NULL,
            prohibition_prompt TEXT NOT NULL,
            prompt_source TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id)
                REFERENCES projects (id)
                ON DELETE CASCADE
        )
        """
    )

    connection.commit()
    connection.close()


def save_project_prompt(
    project_id,
    creative_direction,
    main_prompt,
    prohibition_prompt,
    prompt_source
):
    """
    حفظ برومبت جديد تابع لمشروع معين.
    """
    connection = get_connection()
    cursor = connection.cursor()

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO project_prompts (
            project_id,
            creative_direction,
            main_prompt,
            prohibition_prompt,
            prompt_source,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            project_id,
            creative_direction,
            main_prompt,
            prohibition_prompt,
            prompt_source,
            created_at
        )
    )

    prompt_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return prompt_id


def get_prompts_by_project_id(project_id):
    """
    قراءة جميع البرومبتات التابعة لمشروع معين،
    من الأحدث إلى الأقدم.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM project_prompts
        WHERE project_id = ?
        ORDER BY id DESC
        """,
        (project_id,)
    )

    rows = cursor.fetchall()
    connection.close()

    return [
        dict(row)
        for row in rows
    ]


def get_latest_prompt_by_project_id(project_id):
    """
    قراءة أحدث برومبت محفوظ لمشروع معين.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM project_prompts
        WHERE project_id = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (project_id,)
    )

    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None

    return dict(row)


def delete_prompt(prompt_id):
    """
    حذف برومبت واحد من قاعدة البيانات باستخدام رقمه.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM project_prompts
        WHERE id = ?
        """,
        (prompt_id,)
    )

    deleted_rows = cursor.rowcount

    connection.commit()
    connection.close()

    return deleted_rows > 0


if __name__ == "__main__":
    init_prompt_database()

    print(
        "Project prompts table created successfully."
    )