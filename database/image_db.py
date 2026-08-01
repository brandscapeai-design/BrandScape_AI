from datetime import datetime

from database.db import get_connection


def init_image_database():
    """
    إنشاء جدول الصور المولدة إذا لم يكن موجودًا.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS generated_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            prompt_id INTEGER NOT NULL,
            model_key TEXT NOT NULL,
            model_id TEXT NOT NULL,
            model_name TEXT NOT NULL,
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
    project_id,
    prompt_id,
    model_key,
    model_id,
    model_name,
    aspect_ratio,
    image_path,
    original_url,
    width,
    height,
    content_type
):
    """
    حفظ معلومات صورة مولدة داخل قاعدة البيانات.
    """
    connection = get_connection()
    cursor = connection.cursor()

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO generated_images (
            project_id,
            prompt_id,
            model_key,
            model_id,
            model_name,
            aspect_ratio,
            image_path,
            original_url,
            width,
            height,
            content_type,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            project_id,
            prompt_id,
            model_key,
            model_id,
            model_name,
            aspect_ratio,
            image_path,
            original_url,
            width,
            height,
            content_type,
            created_at
        )
    )

    image_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return image_id


def get_images_by_project_id(project_id):
    """
    قراءة جميع الصور التابعة لمشروع معين،
    من الأحدث إلى الأقدم.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM generated_images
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


def get_image_by_id(image_id):
    """
    قراءة صورة واحدة باستخدام رقمها.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM generated_images
        WHERE id = ?
        """,
        (image_id,)
    )

    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None

    return dict(row)


def delete_image_record(image_id):
    """
    حذف سجل الصورة من قاعدة البيانات.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM generated_images
        WHERE id = ?
        """,
        (image_id,)
    )

    deleted_rows = cursor.rowcount

    connection.commit()
    connection.close()

    return deleted_rows > 0


if __name__ == "__main__":
    init_image_database()

    print(
        "Generated images table created successfully."
    )