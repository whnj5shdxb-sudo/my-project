import os
import sys
import secrets
from werkzeug.security import generate_password_hash
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
from app import create_app
from app.models import db, User, Role, UserRole


def main():
    app = create_app()
    with app.app_context():
        db.create_all()
        username = os.getenv("ADMIN_USERNAME", "admin")
        password = os.getenv("ADMIN_PASSWORD")
        if not password:
            password = secrets.token_urlsafe(12)
        user = User.query.filter_by(username=username).first()
        if user:
            user.password_hash = generate_password_hash(password)
            print(f"[update] user={username}")
        else:
            user = User(username=username, password_hash=generate_password_hash(password))
            db.session.add(user)
            print(f"[create] user={username}")
        # ensure role admin exists and assigned
        role = Role.query.filter_by(name="admin").first()
        if not role:
            role = Role(name="admin")
            db.session.add(role)
            db.session.flush()
        link = UserRole.query.filter_by(user_id=user.id, role_id=role.id).first()
        if not link:
            db.session.flush()
            link = UserRole(user_id=user.id, role_id=role.id)
            db.session.add(link)
        db.session.commit()
        print(f"[credentials] username={username} password={password}")


if __name__ == "__main__":
    main()
