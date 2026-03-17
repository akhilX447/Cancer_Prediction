import os

from app import create_app
from app.extensions import db
from app.models import User


def main():
    app = create_app()
    admin_email = os.getenv("ADMIN_EMAIL", "admin@oncolens.local")
    admin_password = os.getenv("ADMIN_PASSWORD", "ChangeMe123!")
    admin_name = os.getenv("ADMIN_NAME", "Admin User")

    with app.app_context():
        db.create_all()

        existing = User.query.filter_by(email=admin_email.lower()).first()
        if existing:
            print("Admin already exists.")
            return

        user = User(full_name=admin_name, email=admin_email.lower(), role="admin")
        user.set_password(admin_password)
        db.session.add(user)
        db.session.commit()
        print("Admin user created.")


if __name__ == "__main__":
    main()
