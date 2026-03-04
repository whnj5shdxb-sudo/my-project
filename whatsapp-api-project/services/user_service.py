from typing import Optional, List
import logging
from models import User, Contact, db


class UserService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def create_user(self, username: str, email: str, password: str, phone_number: str | None = None) -> Optional[User]:
        try:
            user = User(username=username, email=email, phone_number=phone_number)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            self.logger.info(f"create_user: {username}")
            return user
        except Exception as e:
            db.session.rollback()
            self.logger.error(f"create_user error: {e}")
            return None

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        try:
            user = User.query.filter((User.username == username) | (User.email == username)).first()
            if user and user.check_password(password):
                return user
            return None
        except Exception as e:
            self.logger.error(f"authenticate_user error: {e}")
            return None

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        try:
            return User.query.get(user_id)
        except Exception as e:
            self.logger.error(f"get_user_by_id error: {e}")
            return None

    def update_user(self, user_id: int, **kwargs) -> bool:
        try:
            user = User.query.get(user_id)
            if not user:
                return False
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            db.session.commit()
            self.logger.info(f"update_user: {user_id}")
            return True
        except Exception as e:
            db.session.rollback()
            self.logger.error(f"update_user error: {e}")
            return False

    def add_contact(self, user_id: int, name: str, phone_number: str, email: str | None = None, tags: str | None = None) -> Optional[Contact]:
        try:
            contact = Contact(name=name, phone_number=phone_number, email=email, tags=tags, user_id=user_id)
            db.session.add(contact)
            db.session.commit()
            self.logger.info(f"add_contact: {name} for user {user_id}")
            return contact
        except Exception as e:
            db.session.rollback()
            self.logger.error(f"add_contact error: {e}")
            return None

    def get_user_contacts(self, user_id: int, limit: int = 100, offset: int = 0) -> List[Contact]:
        try:
            return Contact.query.filter_by(user_id=user_id).offset(offset).limit(limit).all()
        except Exception as e:
            self.logger.error(f"get_user_contacts error: {e}")
            return []

    def search_contacts(self, user_id: int, query: str) -> List[Contact]:
        try:
            return Contact.query.filter(
                Contact.user_id == user_id,
                (Contact.name.contains(query)) | (Contact.phone_number.contains(query)) | (Contact.email.contains(query)),
            ).all()
        except Exception as e:
            self.logger.error(f"search_contacts error: {e}")
            return []


user_service = UserService()

