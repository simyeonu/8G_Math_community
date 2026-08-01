import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    # 보안용 비밀키 설정 (개발용 기본값 설정)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-8g-math-secret-key-2026'
    
    # SQLite DB 경로 설정 (instance/database.db)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 업로드 파일 경로 및 용량 제한 (최대 16MB)
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024