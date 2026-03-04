import sys
import os
sys.path.append(os.getcwd())
from app import create_app, db

app = create_app()
with app.app_context():
    try:
        db.drop_all()
        db.create_all()
        print("Database reset and schema updated!")
    except Exception as e:
        print(f"Error resetting database: {e}")
