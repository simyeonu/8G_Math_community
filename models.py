from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


# =========================
# User 모델
# =========================

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    nickname = db.Column(
        db.String(50),
        nullable=False
    )

    rating = db.Column(
        db.Integer,
        default=1500,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    role = db.Column(
        db.String(20),
        default='user',
        nullable=False
    )


    problems = db.relationship(
        'Problem',
        backref='author',
        lazy=True
    )


    submissions = db.relationship(
        'Submission',
        backref='user',
        lazy=True,
        foreign_keys='Submission.user_id'
    )


    graded_submissions = db.relationship(
        'Submission',
        backref='grader',
        lazy=True,
        foreign_keys='Submission.grader_id'
    )


    def is_admin(self):
        return self.role == 'admin'


    def __repr__(self):
        return f"<User {self.username} ({self.nickname})>"



# =========================
# Problem 모델
# =========================

class Problem(db.Model):
    __tablename__ = 'problems'


    id = db.Column(
        db.Integer,
        primary_key=True
    )


    title = db.Column(
        db.String(200),
        nullable=False
    )


    content = db.Column(
        db.Text,
        nullable=False
    )


    image_file = db.Column(
        db.String(255),
        nullable=True
    )


    difficulty = db.Column(
        db.Integer,
        default=1500,
        nullable=False
    )


    tags = db.Column(
        db.String(200),
        nullable=True
    )


    author_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )


    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


    due_date = db.Column(
        db.DateTime,
        nullable=True
    )


    submissions = db.relationship(
        'Submission',
        backref='problem',
        lazy=True,
        cascade='all, delete-orphan'
    )


    def is_expired(self):
        if self.due_date:
            return datetime.utcnow() > self.due_date
        return False


    def get_tag_list(self):
        if self.tags:
            return [
                t.strip()
                for t in self.tags.split(',')
                if t.strip()
            ]

        return []


    def __repr__(self):
        return f"<Problem #{self.id} {self.title}>"



# =========================
# Submission 모델
# =========================

class Submission(db.Model):
    __tablename__ = 'submissions'


    id = db.Column(
        db.Integer,
        primary_key=True
    )


    content = db.Column(
        db.Text,
        nullable=False
    )


    file_path = db.Column(
        db.String(255),
        nullable=True
    )


    status = db.Column(
        db.String(20),
        default='WAITING',
        nullable=False
    )


    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


    # 제출자
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )


    # 문제
    problem_id = db.Column(
        db.Integer,
        db.ForeignKey(
            'problems.id',
            ondelete='CASCADE'
        ),
        nullable=False
    )


    # 채점 관리자
    grader_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=True
    )


    # 채점 시간
    graded_at = db.Column(
        db.DateTime,
        nullable=True
    )


    def __repr__(self):
        return (
            f"<Submission #{self.id} "
            f"User {self.user_id} "
            f"Problem {self.problem_id}>"
        )
# ==================================
# Rating 변화 기록 모델
# ==================================

class RatingHistory(db.Model):

    __tablename__ = 'rating_history'


    id = db.Column(
        db.Integer,
        primary_key=True
    )


    # 누구의 레이팅 변화인지
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )


    # 어떤 제출 때문에 발생했는지
    submission_id = db.Column(
        db.Integer,
        db.ForeignKey('submissions.id'),
        nullable=False
    )


    # 변경 전 레이팅
    before_rating = db.Column(
        db.Integer,
        nullable=False
    )


    # 변화량
    change = db.Column(
        db.Integer,
        nullable=False
    )


    # 변경 후 레이팅
    after_rating = db.Column(
        db.Integer,
        nullable=False
    )


    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


    # 관계
    user = db.relationship(
        'User',
        backref=db.backref(
            'rating_history',
            lazy=True
        )
    )


    submission = db.relationship(
        'Submission',
        backref=db.backref(
            'rating_record',
            uselist=False
        )
    )


    def __repr__(self):

        return (
            f"<RatingHistory "
            f"{self.user_id} "
            f"{self.change:+}>"
        )