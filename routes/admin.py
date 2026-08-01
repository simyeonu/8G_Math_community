import os
from functools import wraps
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Problem

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# 관리자 접근 권한 확인 데코레이터
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('관리자 권한이 필요합니다.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/')
@login_required
@admin_required
def admin_dashboard():
    problems = Problem.query.order_by(Problem.created_at.desc()).all()
    return render_template('admin/dashboard.html', problems=problems)

@admin_bp.route('/problems/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_problem():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        difficulty = request.form.get('difficulty', type=int) or 1500
        tags = request.form.get('tags')
        due_date_str = request.form.get('due_date')

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M')
            except ValueError:
                try:
                    due_date = datetime.strptime(due_date_str, '%Y-%m-%d')
                except ValueError:
                    pass

        # 이미지 파일 업로드 처리
        image_filename = None
        if 'image_file' in request.files:
            file = request.files['image_file']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                # 중복 방지 타임스탬프 부여
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S_')
                image_filename = timestamp + filename
                save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], image_filename)
                file.save(save_path)

        problem = Problem(
            title=title,
            content=content,
            difficulty=difficulty,
            tags=tags,
            due_date=due_date,
            image_file=image_filename,
            author_id=current_user.id
        )

        db.session.add(problem)
        db.session.commit()

        flash('문제가 성공적으로 등록되었습니다.', 'success')
        return redirect(url_for('problems.detail', problem_id=problem.id))

    return render_template('admin/create_problem.html')