from app.models import db, GroupTask


class GroupService:
    def create_task(self, name):
        t = GroupTask(name=name)
        db.session.add(t)
        db.session.commit()
        return t

    def list_tasks(self):
        return GroupTask.query.all()
