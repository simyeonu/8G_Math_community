from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Problem, Submission, User
from datetime import datetime

problems_bp = Blueprint('problems', __name__, url_prefix='/problems')


# 문제 목록 조회
@problems_bp.route('/')
def index():
    problems = Problem.query.order_by(Problem.created_at.desc()).all()
    return render_template('problems/list.html', problems=problems)


# 문제 작성 페이지 및 등록
@problems_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        difficulty = request.form.get('difficulty', 1500)
        tags = request.form.get('tags', '')

        if not title or not content:
            flash('제목과 내용을 모두 입력해주세요.', 'danger')
            return redirect(url_for('problems.create'))

        new_problem = Problem(
            title=title.strip(),
            content=content.strip(),
            difficulty=int(difficulty),
            tags=tags.strip(),
            author_id=current_user.id
        )
        db.session.add(new_problem)
        db.session.commit()

        flash('문제가 성공적으로 등록되었습니다!', 'success')
        return redirect(url_for('problems.detail', problem_id=new_problem.id))

    return render_template('problems/create.html')


# 문제 상세 보기
@problems_bp.route('/<int:problem_id>')
def detail(problem_id):
    problem = Problem.query.get_or_404(problem_id)
    return render_template('problems/detail.html', problem=problem)


# 풀이 제출
@problems_bp.route('/<int:problem_id>/submit', methods=['POST'])
@login_required
def submit_solution(problem_id):
    problem = Problem.query.get_or_404(problem_id)
    content = request.form.get('content')

    if not content or not content.strip():
        flash('풀이 내용을 입력해주세요.', 'danger')
        return redirect(url_for('problems.detail', problem_id=problem_id))

    new_submission = Submission(
        content=content.strip(),
        problem_id=problem.id,
        user_id=current_user.id,
        status='WAITING'
    )
    
    db.session.add(new_submission)
    db.session.commit()

    flash('풀이가 성공적으로 제출되었습니다!', 'success')
    return redirect(url_for('problems.detail', problem_id=problem_id))


# [새로 추가됨] 전체 제출 내역 페이지
@problems_bp.route('/submissions')
def submission_list():
    # 최신 제출순으로 모든 제출 내역 가져오기
    submissions = Submission.query.order_by(Submission.created_at.desc()).all()
    return render_template('problems/submissions.html', submissions=submissions)