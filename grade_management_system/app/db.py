import sqlite3
from pathlib import Path

import click
from flask import current_app, g


def get_db():
    if "db" not in g:
        database_path = Path(current_app.config["DATABASE"])
        database_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(database_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db(seed=False, reset=False):
    conn = get_db()
    if reset:
        conn.executescript(
            """
            DROP TABLE IF EXISTS scores;
            DROP TABLE IF EXISTS courses;
            DROP TABLE IF EXISTS students;
            """
        )

    schema_path = Path(current_app.root_path) / "schema.sql"
    conn.executescript(schema_path.read_text(encoding="utf-8"))
    if seed:
        seed_demo_data(conn)
    conn.commit()


def has_schema():
    row = get_db().execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='students'"
    ).fetchone()
    return row is not None


def ensure_database(seed=True):
    if not has_schema():
        init_db(seed=seed, reset=False)


def seed_demo_data(conn):
    students = [
        ("202401001", "张明", "男", "电子信息工程", "电信2401", 2024, "13800000001"),
        ("202401002", "李雪", "女", "电子信息工程", "电信2401", 2024, "13800000002"),
        ("202401003", "王浩", "男", "通信工程", "通信2402", 2024, "13800000003"),
        ("202401004", "赵敏", "女", "人工智能", "智能2401", 2024, "13800000004"),
        ("202401005", "陈晨", "男", "计算机科学与技术", "计科2403", 2024, "13800000005"),
    ]
    courses = [
        ("PY101", "Python及其工程应用", 3.0, "周老师"),
        ("DS201", "数据结构", 4.0, "刘老师"),
        ("DB301", "数据库原理", 3.0, "王老师"),
    ]

    conn.executemany(
        """
        INSERT OR IGNORE INTO students
            (student_no, name, gender, major, class_name, enrolled_year, phone)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        students,
    )
    conn.executemany(
        """
        INSERT OR IGNORE INTO courses (course_code, name, credit, teacher)
        VALUES (?, ?, ?, ?)
        """,
        courses,
    )

    student_ids = {
        row["student_no"]: row["id"]
        for row in conn.execute("SELECT id, student_no FROM students").fetchall()
    }
    course_ids = {
        row["course_code"]: row["id"]
        for row in conn.execute("SELECT id, course_code FROM courses").fetchall()
    }
    scores = [
        (student_ids["202401001"], course_ids["PY101"], "2025-2026-2", 88, 91),
        (student_ids["202401002"], course_ids["PY101"], "2025-2026-2", 92, 95),
        (student_ids["202401003"], course_ids["PY101"], "2025-2026-2", 74, 80),
        (student_ids["202401004"], course_ids["DS201"], "2025-2026-2", 85, 89),
        (student_ids["202401005"], course_ids["DB301"], "2025-2026-2", 79, 83),
    ]
    conn.executemany(
        """
        INSERT OR IGNORE INTO scores
            (student_id, course_id, term, usual_score, exam_score)
        VALUES (?, ?, ?, ?, ?)
        """,
        scores,
    )


@click.command("init-db")
@click.option("--seed", is_flag=True, help="Insert demo students, courses and scores.")
@click.option("--reset", is_flag=True, help="Drop existing tables before initialization.")
def init_db_command(seed, reset):
    init_db(seed=seed, reset=reset)
    click.echo("Database initialized.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
