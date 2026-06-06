import tempfile
import unittest
from pathlib import Path

from app import create_app
from app import db


class GradeSystemTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        database = Path(self.tmp.name) / "test.sqlite3"
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": str(database),
                "SECRET_KEY": "test-key",
                "ADMIN_USERNAME": "admin",
                "ADMIN_PASSWORD": "admin123",
            }
        )
        with self.app.app_context():
            db.init_db(seed=True, reset=True)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def login(self):
        return self.client.post(
            "/login",
            data={"username": "admin", "password": "admin123"},
            follow_redirects=True,
        )

    def test_login_required_for_dashboard(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_dashboard_after_login(self):
        response = self.login()
        text = response.get_data(as_text=True)
        self.assertIn("成绩管理工作台", text)
        self.assertIn("课程统计", text)

    def test_create_student(self):
        self.login()
        response = self.client.post(
            "/students/new",
            data={
                "student_no": "202499001",
                "name": "测试学生",
                "gender": "女",
                "major": "软件工程",
                "class_name": "软工2401",
                "enrolled_year": "2024",
                "phone": "13900000000",
            },
            follow_redirects=True,
        )
        text = response.get_data(as_text=True)
        self.assertIn("测试学生", text)
        self.assertIn("学生信息已新增", text)

    def test_score_export_csv(self):
        self.login()
        response = self.client.get("/export/scores.csv")
        text = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("学期,学号,姓名", text)
        self.assertIn("Python及其工程应用", text)

    def test_score_validation(self):
        self.login()
        response = self.client.post(
            "/scores/new",
            data={
                "student_id": "1",
                "course_id": "1",
                "term": "2025-2026-2",
                "usual_score": "110",
                "exam_score": "90",
            },
            follow_redirects=True,
        )
        self.assertIn("平时成绩必须在 0 到 100 之间", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
