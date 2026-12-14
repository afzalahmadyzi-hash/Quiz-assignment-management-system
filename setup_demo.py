"""Create a fresh local QAMS database with the development demo accounts."""

from app import create_app
from models import db


app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()
    result = app.test_cli_runner().invoke(args=["seed-db"])
    if result.exit_code != 0:
        print(result.output)
        raise SystemExit(result.exit_code)
    print(result.output or "Demo database created successfully.")
    print("Student: student@example.com / student123")
    print("Teacher: teacher@example.com / teacher123")
    print("Admin: admin@example.com / admin123")
