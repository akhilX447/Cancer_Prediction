from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from .extensions import db


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login_at = db.Column(db.DateTime)

    predictions = db.relationship(
        "Prediction",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == "admin"


class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    input_data = db.Column(db.JSON, nullable=False)
    prediction = db.Column(db.String(64), nullable=False)
    probability = db.Column(db.Float)

    user = db.relationship("User", back_populates="predictions")


class ModelArtifact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.String(64), unique=True, nullable=False)
    trained_at = db.Column(db.DateTime, default=datetime.utcnow)
    metrics = db.Column(db.JSON)
    feature_list = db.Column(db.JSON)
    target_column = db.Column(db.String(128))
    path = db.Column(db.String(255))
    trained_by_id = db.Column(db.Integer, db.ForeignKey("user.id"))
