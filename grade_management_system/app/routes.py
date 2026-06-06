import csv
import io
from functools import wraps

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from . import db
from . import models


bp = Blueprint("main", __name__)


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("main.login", next=request.path))
        return view(**kwargs)

    return wrapped_view


def _handle_form_error(error, message):
    if models.is_integrity_error(error):
        flash("保存失败：编号或同一学期成绩已存在，请检查唯一字段。", "error")
    elif isinstance(error, models.ValidationError):
        flash(str(error), "error")
    else:
        flash(message, "error")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if session.get("logged_in"):
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if (
            username == current_app.config["ADMIN_USERNAME"]
            and password == current_app.config["ADMIN_PASSWORD"]
        ):
            session.clear()
            session["logged_in"] = True
            session["username"] = username
            flash("登录成功。", "success")
            return redirect(request.args.get("next") or url_for("main.dashboard"))
        flash("用户名或密码错误。", "error")

    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("已退出登录。", "success")
    return redirect(url_for("main.login"))


@bp.route("/health")
def health():
    return {"status": "ok"}


@bp.route("/")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        counts=models.dashboard_counts(),
        stats=models.course_statistics(),
        recent_scores=models.recent_scores(),
    )


@bp.route("/reset-demo", methods=("POST",))
@login_required
def reset_demo():
    db.init_db(seed=True, reset=True)
    flash("演示数据已重新初始化。", "success")
    return redirect(url_for("main.dashboard"))


@bp.route("/students")
@login_required
def students():
    keyword = request.args.get("keyword", "")
    return render_template(
        "students.html",
        students=models.list_students(keyword),
        keyword=keyword,
    )


@bp.route("/students/new", methods=("GET", "POST"))
@login_required
def student_new():
    if request.method == "POST":
        try:
            models.create_student(request.form)
            flash("学生信息已新增。", "success")
            return redirect(url_for("main.students"))
        except Exception as error:
            _handle_form_error(error, "保存学生信息失败。")

    return render_template("student_form.html", student=request.form, action="新增学生")


@bp.route("/students/<int:student_id>/edit", methods=("GET", "POST"))
@login_required
def student_edit(student_id):
    student = models.get_student(student_id)
    if student is None:
        abort(404)

    if request.method == "POST":
        try:
            models.update_student(student_id, request.form)
            flash("学生信息已更新。", "success")
            return redirect(url_for("main.students"))
        except Exception as error:
            _handle_form_error(error, "更新学生信息失败。")
            student = request.form

    return render_template("student_form.html", student=student, action="编辑学生")


@bp.route("/students/<int:student_id>/delete", methods=("POST",))
@login_required
def student_delete(student_id):
    models.delete_student(student_id)
    flash("学生及其成绩记录已删除。", "success")
    return redirect(url_for("main.students"))


@bp.route("/courses")
@login_required
def courses():
    keyword = request.args.get("keyword", "")
    return render_template(
        "courses.html",
        courses=models.list_courses(keyword),
        keyword=keyword,
    )


@bp.route("/courses/new", methods=("GET", "POST"))
@login_required
def course_new():
    if request.method == "POST":
        try:
            models.create_course(request.form)
            flash("课程信息已新增。", "success")
            return redirect(url_for("main.courses"))
        except Exception as error:
            _handle_form_error(error, "保存课程信息失败。")

    return render_template("course_form.html", course=request.form, action="新增课程")


@bp.route("/courses/<int:course_id>/edit", methods=("GET", "POST"))
@login_required
def course_edit(course_id):
    course = models.get_course(course_id)
    if course is None:
        abort(404)

    if request.method == "POST":
        try:
            models.update_course(course_id, request.form)
            flash("课程信息已更新。", "success")
            return redirect(url_for("main.courses"))
        except Exception as error:
            _handle_form_error(error, "更新课程信息失败。")
            course = request.form

    return render_template("course_form.html", course=course, action="编辑课程")


@bp.route("/courses/<int:course_id>/delete", methods=("POST",))
@login_required
def course_delete(course_id):
    models.delete_course(course_id)
    flash("课程及其成绩记录已删除。", "success")
    return redirect(url_for("main.courses"))


@bp.route("/scores")
@login_required
def scores():
    keyword = request.args.get("keyword", "")
    course_id = request.args.get("course_id", "")
    term = request.args.get("term", "")
    return render_template(
        "scores.html",
        scores=models.list_scores(keyword, course_id, term),
        courses=models.list_courses(),
        keyword=keyword,
        selected_course_id=course_id,
        selected_term=term,
    )


@bp.route("/scores/new", methods=("GET", "POST"))
@login_required
def score_new():
    if request.method == "POST":
        try:
            models.create_score(request.form)
            flash("成绩记录已新增。", "success")
            return redirect(url_for("main.scores"))
        except Exception as error:
            _handle_form_error(error, "保存成绩记录失败。")

    return render_template(
        "score_form.html",
        score=request.form,
        students=models.list_students(),
        courses=models.list_courses(),
        action="新增成绩",
    )


@bp.route("/scores/<int:score_id>/edit", methods=("GET", "POST"))
@login_required
def score_edit(score_id):
    score = models.get_score(score_id)
    if score is None:
        abort(404)

    if request.method == "POST":
        try:
            models.update_score(score_id, request.form)
            flash("成绩记录已更新。", "success")
            return redirect(url_for("main.scores"))
        except Exception as error:
            _handle_form_error(error, "更新成绩记录失败。")
            score = request.form

    return render_template(
        "score_form.html",
        score=score,
        students=models.list_students(),
        courses=models.list_courses(),
        action="编辑成绩",
    )


@bp.route("/scores/<int:score_id>/delete", methods=("POST",))
@login_required
def score_delete(score_id):
    models.delete_score(score_id)
    flash("成绩记录已删除。", "success")
    return redirect(url_for("main.scores"))


@bp.route("/export/scores.csv")
@login_required
def export_scores():
    keyword = request.args.get("keyword", "")
    course_id = request.args.get("course_id", "")
    term = request.args.get("term", "")
    rows = models.list_scores(keyword, course_id, term)

    output = io.StringIO()
    output.write("\ufeff")
    writer = csv.writer(output)
    writer.writerow(
        [
            "学期",
            "学号",
            "姓名",
            "班级",
            "课程编号",
            "课程名称",
            "平时成绩",
            "考试成绩",
            "总评成绩",
            "等级",
        ]
    )
    for row in rows:
        writer.writerow(
            [
                row["term"],
                row["student_no"],
                row["student_name"],
                row["class_name"],
                row["course_code"],
                row["course_name"],
                row["usual_score"],
                row["exam_score"],
                row["final_score"],
                row["grade_level"],
            ]
        )

    return Response(
        output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=scores.csv"},
    )
