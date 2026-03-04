import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app
from models import db, User

app = create_app()

with app.app_context():
    db.create_all()
    user = User.query.filter_by(username="admin").first()
    if not user:
        user = User(username="admin", email="admin@example.com")
        user.set_password("admin123")
        db.session.add(user)
        db.session.commit()
        print("created admin user: admin / admin123")
    else:
        print("admin user already exists")
