from email.policy import default

from flask_login import UserMixin
from appfleshi import database, login_manager
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(database.Model, UserMixin):
    id = database.Column(database.Integer, primary_key=True)
    username = database.Column(database.String, unique=True, nullable=False)
    email = database.Column(database.String, unique=True, nullable=False)
    password = database.Column(database.String, nullable=False)
    profile_pic = database.Column(database.String, nullable=False, default='default.jpg')
    photos = database.relationship('Photo', backref='user', lazy=True)
    bio = database.Column(database.String(160), nullable=True, default='')

    def __repr__(self):
        return f'User("{self.username}", "{self.email}")'

class Photo(database.Model):
    id = database.Column(database.Integer, primary_key=True)
    file_name = database.Column(database.String(255), default="default.png")
    upload_file = database.Column(database.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    user_id = database.Column(database.Integer, database.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f'<Photo {self.file_name}>'