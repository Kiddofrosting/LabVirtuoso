"""User Model - LabVirtuoso"""
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from flask_login import UserMixin
from app.extensions import mongo, bcrypt
from bson.objectid import ObjectId


class User(UserMixin):
    """
    User model with roles: student, instructor, admin
    Registration always creates 'student' role.
    Instructor/admin assigned by admin only.
    """

    def __init__(self, user_data: Dict[str, Any]):
        self.id = str(user_data.get('_id', ''))
        self.email = user_data.get('email', '')
        self.username = user_data.get('username', '')
        self.password_hash = user_data.get('password_hash', '')
        self.role = user_data.get('role', 'student')
        self.first_name = user_data.get('first_name', '')
        self.last_name = user_data.get('last_name', '')
        self.school = user_data.get('school', '')
        self.grade_level = user_data.get('grade_level', '')
        self.created_at = user_data.get('created_at', datetime.now(timezone.utc))
        self.last_login = user_data.get('last_login')
        self._is_active = user_data.get('is_active', True)
        self.profile = user_data.get('profile', {})
        self.badges = user_data.get('badges', [])
        self.total_score = user_data.get('total_score', 0)
        self.experiments_completed = user_data.get('experiments_completed', 0)

    def get_id(self):
        return self.id

    @property
    def is_active(self):
        return self._is_active

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_instructor(self):
        return self.role in ['instructor', 'admin']

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    def to_dict(self, include_sensitive=False) -> Dict[str, Any]:
        data = {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'role': self.role,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'school': self.school,
            'grade_level': self.grade_level,
            'created_at': self.created_at.isoformat() if hasattr(self.created_at, 'isoformat') else str(self.created_at),
            'last_login': self.last_login.isoformat() if self.last_login and hasattr(self.last_login, 'isoformat') else None,
            'is_active': self._is_active,
            'profile': self.profile,
            'badges': self.badges,
            'total_score': self.total_score,
            'experiments_completed': self.experiments_completed,
        }
        return data

    @staticmethod
    def create_user(email, username, password, first_name='', last_name='',
                    school='', grade_level='') -> Optional['User']:
        """Registration always creates 'student' role - never accept role from input."""
        existing = mongo.db.users.find_one({
            '$or': [{'email': email.lower()}, {'username': username}]
        })
        if existing:
            return None

        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        user_doc = {
            'email': email.lower(),
            'username': username,
            'password_hash': password_hash,
            'role': 'student',  # ALWAYS student at registration
            'first_name': first_name,
            'last_name': last_name,
            'school': school,
            'grade_level': grade_level,
            'created_at': datetime.now(timezone.utc),
            'last_login': None,
            'is_active': True,
            'profile': {},
            'badges': [],
            'total_score': 0,
            'experiments_completed': 0,
        }
        result = mongo.db.users.insert_one(user_doc)
        user_doc['_id'] = result.inserted_id
        return User(user_doc)

    @staticmethod
    def get_by_id(user_id: str) -> Optional['User']:
        try:
            doc = mongo.db.users.find_one({'_id': ObjectId(user_id)})
            return User(doc) if doc else None
        except Exception:
            return None

    @staticmethod
    def get_by_email(email: str) -> Optional['User']:
        doc = mongo.db.users.find_one({'email': email.lower()})
        return User(doc) if doc else None

    @staticmethod
    def get_by_username(username: str) -> Optional['User']:
        doc = mongo.db.users.find_one({'username': username})
        return User(doc) if doc else None

    def update_last_login(self):
        now = datetime.now(timezone.utc)
        mongo.db.users.update_one(
            {'_id': ObjectId(self.id)},
            {'$set': {'last_login': now}}
        )
        self.last_login = now

    def update_stats(self, score: float):
        mongo.db.users.update_one(
            {'_id': ObjectId(self.id)},
            {
                '$inc': {'total_score': score, 'experiments_completed': 1}
            }
        )
