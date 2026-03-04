from app.models import db, Account


class AccountService:
    def create(self, phone, label=None):
        acc = Account(phone=phone, label=label)
        db.session.add(acc)
        db.session.commit()
        return acc

    def list(self):
        return Account.query.all()
