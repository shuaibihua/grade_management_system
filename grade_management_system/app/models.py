import sqlite3

from .db import get_db


class ValidationError(ValueError):
    pass


def _text(value):
    return (value or "").strip()


def _required(data, field, label):
    value = _text(data.get(field))
    if not value:
        raise ValidationError(f"{label}不能为空")
    return value


def _score(value, label):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label}必须是数字")
    if number < 0 or number > 100:
        raise ValidationError(f"{label}必须在 0 到 100 之间")
    return number


def _int_or_none(value, label):
    value = _text(value)
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        raise ValidationError(f"{label}必须是整数")


def _credit(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError("学分必须是数字")
    if number < 0:
        raise ValidationError("学分不能为负数")
    return number


def list_students(keyword=""):
    params = []
    where = ""
    keyword = _text(keyword)
    if keyword:
        where = """
            WHERE s.student_no LIKE ?
               OR s.name LIKE ?
               OR s.major LIKE ?
               OR s.class_name LIKE ?
        """
        like = f"%{keyword}%"
        params.extend([like, like, like, like])

    return get_db().execute(
        f"""
        SELECT
            s.*,
            COUNT(sc.id) AS score_count,
            ROUND(AVG(sc.usual_score * 0.4 + sc.exam_score * 0.6), 1) AS avg_final
        FROM students s
        LEFT JOIN scores sc ON sc.student_id = s.id
        {where}
        GROUP BY s.id
        ORDER BY s.student_no
        """,
        params,
    ).fetchall()


def get_student(student_id):
    return get_db().execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()


def create_student(data):
    student = {
        "student_no": _required(data, "student_no", "学号"),
        "name": _required(data, "name", "姓名"),
        "gender": _text(data.get("gender")),
        "major": _text(data.get("major")),
        "class_name": _text(data.get("class_name")),
        "enrolled_year": _int_or_none(data.get("enrolled_year"), "入学年份"),
        "phone": _text(data.get("phone")),
    }
    conn = get_db()
    conn.execute(
        """
        INSERT INTO students
            (student_no, name, gender, major, class_name, enrolled_year, phone)
        VALUES
            (:student_no, :name, :gender, :major, :class_name, :enrolled_year, :phone)
        """,
        student,
    )
    conn.commit()


def update_student(student_id, data):
    student = {
        "id": student_id,
        "student_no": _required(data, "student_no", "学号"),
        "name": _required(data, "name", "姓名"),
        "gender": _text(data.get("gender")),
        "major": _text(data.get("major")),
        "class_name": _text(data.get("class_name")),
        "enrolled_year": _int_or_none(data.get("enrolled_year"), "入学年份"),
        "phone": _text(data.get("phone")),
    }
    conn = get_db()
    conn.execute(
        """
        UPDATE students
           SET student_no = :student_no,
               name = :name,
               gender = :gender,
               major = :major,
               class_name = :class_name,
               enrolled_year = :enrolled_year,
               phone = :phone
         WHERE id = :id
        """,
        student,
    )
    conn.commit()


def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()


def list_courses(keyword=""):
    params = []
    where = ""
    keyword = _text(keyword)
    if keyword:
        where = "WHERE c.course_code LIKE ? OR c.name LIKE ? OR c.teacher LIKE ?"
        like = f"%{keyword}%"
        params.extend([like, like, like])

    return get_db().execute(
        f"""
        SELECT
            c.*,
            COUNT(sc.id) AS score_count,
            ROUND(AVG(sc.usual_score * 0.4 + sc.exam_score * 0.6), 1) AS avg_final
        FROM courses c
        LEFT JOIN scores sc ON sc.course_id = c.id
        {where}
        GROUP BY c.id
        ORDER BY c.course_code
        """,
        params,
    ).fetchall()


def get_course(course_id):
    return get_db().execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()


def create_course(data):
    course = {
        "course_code": _required(data, "course_code", "课程编号"),
        "name": _required(data, "name", "课程名称"),
        "credit": _credit(data.get("credit", 0)),
        "teacher": _text(data.get("teacher")),
    }
    conn = get_db()
    conn.execute(
        """
        INSERT INTO courses (course_code, name, credit, teacher)
        VALUES (:course_code, :name, :credit, :teacher)
        """,
        course,
    )
    conn.commit()


def update_course(course_id, data):
    course = {
        "id": course_id,
        "course_code": _required(data, "course_code", "课程编号"),
        "name": _required(data, "name", "课程名称"),
        "credit": _credit(data.get("credit", 0)),
        "teacher": _text(data.get("teacher")),
    }
    conn = get_db()
    conn.execute(
        """
        UPDATE courses
           SET course_code = :course_code,
               name = :name,
               credit = :credit,
               teacher = :teacher
         WHERE id = :id
        """,
        course,
    )
    conn.commit()


def delete_course(course_id):
    conn = get_db()
    conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()


def list_scores(keyword="", course_id="", term=""):
    filters = []
    params = []
    keyword = _text(keyword)
    if keyword:
        filters.append(
            """
            (st.student_no LIKE ?
             OR st.name LIKE ?
             OR c.course_code LIKE ?
             OR c.name LIKE ?)
            """
        )
        like = f"%{keyword}%"
        params.extend([like, like, like, like])
    if _text(course_id):
        filters.append("c.id = ?")
        params.append(int(course_id))
    if _text(term):
        filters.append("sc.term = ?")
        params.append(_text(term))

    where = "WHERE " + " AND ".join(filters) if filters else ""
    return get_db().execute(
        f"""
        SELECT
            sc.*,
            st.student_no,
            st.name AS student_name,
            st.class_name,
            c.course_code,
            c.name AS course_name,
            ROUND(sc.usual_score * 0.4 + sc.exam_score * 0.6, 1) AS final_score,
            CASE
                WHEN sc.usual_score * 0.4 + sc.exam_score * 0.6 >= 90 THEN '优秀'
                WHEN sc.usual_score * 0.4 + sc.exam_score * 0.6 >= 80 THEN '良好'
                WHEN sc.usual_score * 0.4 + sc.exam_score * 0.6 >= 70 THEN '中等'
                WHEN sc.usual_score * 0.4 + sc.exam_score * 0.6 >= 60 THEN '及格'
                ELSE '不及格'
            END AS grade_level
        FROM scores sc
        JOIN students st ON st.id = sc.student_id
        JOIN courses c ON c.id = sc.course_id
        {where}
        ORDER BY sc.term DESC, c.course_code, st.student_no
        """,
        params,
    ).fetchall()


def get_score(score_id):
    return get_db().execute("SELECT * FROM scores WHERE id = ?", (score_id,)).fetchone()


def create_score(data):
    score = {
        "student_id": int(data.get("student_id")),
        "course_id": int(data.get("course_id")),
        "term": _required(data, "term", "学期"),
        "usual_score": _score(data.get("usual_score"), "平时成绩"),
        "exam_score": _score(data.get("exam_score"), "考试成绩"),
    }
    conn = get_db()
    conn.execute(
        """
        INSERT INTO scores (student_id, course_id, term, usual_score, exam_score)
        VALUES (:student_id, :course_id, :term, :usual_score, :exam_score)
        """,
        score,
    )
    conn.commit()


def update_score(score_id, data):
    score = {
        "id": score_id,
        "student_id": int(data.get("student_id")),
        "course_id": int(data.get("course_id")),
        "term": _required(data, "term", "学期"),
        "usual_score": _score(data.get("usual_score"), "平时成绩"),
        "exam_score": _score(data.get("exam_score"), "考试成绩"),
    }
    conn = get_db()
    conn.execute(
        """
        UPDATE scores
           SET student_id = :student_id,
               course_id = :course_id,
               term = :term,
               usual_score = :usual_score,
               exam_score = :exam_score,
               updated_at = CURRENT_TIMESTAMP
         WHERE id = :id
        """,
        score,
    )
    conn.commit()


def delete_score(score_id):
    conn = get_db()
    conn.execute("DELETE FROM scores WHERE id = ?", (score_id,))
    conn.commit()


def course_statistics():
    return get_db().execute(
        """
        SELECT
            c.course_code,
            c.name,
            COUNT(sc.id) AS score_count,
            ROUND(AVG(sc.usual_score * 0.4 + sc.exam_score * 0.6), 1) AS avg_score,
            ROUND(MAX(sc.usual_score * 0.4 + sc.exam_score * 0.6), 1) AS max_score,
            ROUND(MIN(sc.usual_score * 0.4 + sc.exam_score * 0.6), 1) AS min_score,
            ROUND(
                SUM(CASE WHEN sc.usual_score * 0.4 + sc.exam_score * 0.6 >= 60 THEN 1 ELSE 0 END)
                * 100.0 / NULLIF(COUNT(sc.id), 0),
                1
            ) AS pass_rate
        FROM courses c
        LEFT JOIN scores sc ON sc.course_id = c.id
        GROUP BY c.id
        ORDER BY c.course_code
        """
    ).fetchall()


def dashboard_counts():
    conn = get_db()
    return {
        "students": conn.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        "courses": conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0],
        "scores": conn.execute("SELECT COUNT(*) FROM scores").fetchone()[0],
        "avg_final": conn.execute(
            "SELECT ROUND(AVG(usual_score * 0.4 + exam_score * 0.6), 1) FROM scores"
        ).fetchone()[0],
    }


def recent_scores(limit=6):
    return get_db().execute(
        """
        SELECT
            sc.updated_at,
            st.student_no,
            st.name AS student_name,
            c.name AS course_name,
            sc.term,
            ROUND(sc.usual_score * 0.4 + sc.exam_score * 0.6, 1) AS final_score
        FROM scores sc
        JOIN students st ON st.id = sc.student_id
        JOIN courses c ON c.id = sc.course_id
        ORDER BY sc.updated_at DESC, sc.id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()


def is_integrity_error(error):
    return isinstance(error, sqlite3.IntegrityError)
