from app.models import db, User


class UserService:
    def create(self, username, password_hash):
        u = User(username=username, password_hash=password_hash)
        db.session.add(u)
        db.session.commit()
        return u

    def find_by_username(self, username):
        return User.query.filter_by(username=username).first()
