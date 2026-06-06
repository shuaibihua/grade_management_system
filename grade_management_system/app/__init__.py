import os
from pathlib import Path

from flask import Flask

from . import db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    default_database = Path(app.instance_path) / "grades.sqlite3"
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "grade-system-dev-key"),
        DATABASE=os.environ.get("GRADE_DB", str(default_database)),
        ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME", "admin"),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD", "admin123"),
    )

    if test_config is not None:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    with app.app_context():
        db.ensure_database(seed=not app.config.get("TESTING", False))

    from . import routes

    app.register_blueprint(routes.bp)
    return app
