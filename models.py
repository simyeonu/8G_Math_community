from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# 1. 회원 모델
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    nickname = db.Column(db.String(50), nullable=False)
    rating = db.Column(db.Integer, default=1500, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    role = db.Column(db.String(20), default='user', nullable=False)  # 'admin' 또는 'user'

    # 관계 설정
    problems = db.relationship('Problem', backref='author', lazy=True)
    submissions = db.relationship('Submission', backref='user', lazy=True)

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f"<User {self.username} ({self.nickname})>"


# 2. 문제 모델
class Problem(db.Model):
    __tablename__ = 'problems'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image_file = db.Column(db.String(255), nullable=True)
    difficulty = db.Column(db.Integer, default=1500, nullable=False)
    tags = db.Column(db.String(200), nullable=True)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=True)

    # 관계 설정 (문제가 삭제되면 제출된 풀이도 함께 자동 삭제)
    submissions = db.relationship('Submission', backref='problem', lazy=True, cascade='all, delete-orphan')

    def is_expired(self):
        if self.due_date:
            return datetime.utcnow() > self.due_date
        return False

    def get_tag_list(self):
        if self.tags:
            return [t.strip() for t in self.tags.split(',') if t.strip()]
        return []

    def __repr__(self):
        return f"<Problem #{self.id} {self.title}>"


# 3. 풀이 제출 모델
class Submission(db.Model):
    __tablename__ = 'submissions'

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)          # 풀이 내용 (LaTeX 수식)
    file_path = db.Column(db.String(255), nullable=True)  # 첨부파일 (선택)
    status = db.Column(db.String(20), default='WAITING', nullable=False) # WAITING, CORRECT, WRONG
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 외래키
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    problem_id = db.Column(db.Integer, db.ForeignKey('problems.id', ondelete='CASCADE'), nullable=False)

    def __repr__(self):
        return f"<Submission #{self.id} by User #{self.user_id} for Problem #{self.problem_id}>"