import os
from flask import Flask, render_template, send_from_directory
from flask_login import LoginManager
from werkzeug.security import generate_password_hash
from config import Config
from models import db, User
from routes.profile import profile_bp

login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # 필수 디렉터리 생성
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)

    # Database & Flask-Login 초기화
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = "로그인이 필요한 서비스입니다."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Blueprint 등록
    from routes.auth import auth_bp
    from routes.problems import problems_bp
    from routes.submissions import submissions_bp
    from routes.admin import admin_bp
    from routes.ranking import ranking_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(problems_bp)
    app.register_blueprint(submissions_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ranking_bp)
    app.register_blueprint(profile_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    # 업로드 이미지 파일 접근 라우트
    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # DB 테이블 생성 및 초기 관리자 계정 생성
    with app.app_context():
        db.create_all()
        
        # ============================
        # 기본 관리자 계정 생성
        # ============================

        if not User.query.filter_by(username='admin').first():

            default_admin = User(
                username='admin',
                password_hash=generate_password_hash('admin1234'),
                nickname='심연우',
                rating=1500,
                role='admin'
            )

            db.session.add(default_admin)



        # ============================
        # 친구 계정 7명 생성
        # ============================

        friends = [
            ('friend1', '고재희'),
            ('friend2', '변지원'),
            ('friend3', '성진모'),
            ('friend4', '정진호'),
            ('friend5', '한수호'),
            ('friend6', '강윤'),
            ('friend7', '김라희')
        ]


        for username, nickname in friends:

            if not User.query.filter_by(username=username).first():

                user = User(
                    username=username,
                    password_hash=generate_password_hash('1234'),
                    nickname=nickname,
                    rating=1500,
                    role='user'
                )

                db.session.add(user)



        # 한 번에 저장

        db.session.commit()
    return app



app = create_app()


if __name__ == "__main__":
    app.run(debug=True)