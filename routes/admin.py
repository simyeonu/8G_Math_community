import os
from functools import wraps
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from models import (
    db,
    Problem,
    Submission,
    RatingHistory
)

from elo import calculate_elo_change


admin_bp = Blueprint(
    'admin',
    __name__,
    url_prefix='/admin'
)


# ==================================
# 관리자 권한 확인
# ==================================

def admin_required(f):

    @wraps(f)
    def decorated_function(*args, **kwargs):

        if (
            not current_user.is_authenticated
            or not current_user.is_admin()
        ):

            flash(
                '관리자 권한이 필요합니다.',
                'danger'
            )

            return redirect(
                url_for('index')
            )

        return f(*args, **kwargs)

    return decorated_function



# ==================================
# 관리자 대시보드
# ==================================

@admin_bp.route('/')
@login_required
@admin_required
def admin_dashboard():

    problems = (
        Problem.query
        .order_by(
            Problem.created_at.desc()
        )
        .all()
    )

    return render_template(
        'admin/dashboard.html',
        problems=problems
    )



# ==================================
# 문제 생성
# ==================================

@admin_bp.route(
    '/problems/create',
    methods=['GET', 'POST']
)
@login_required
@admin_required
def create_problem():

    if request.method == 'POST':

        title = request.form.get('title')

        content = request.form.get('content')

        difficulty = (
            request.form.get(
                'difficulty',
                type=int
            )
            or 1500
        )

        tags = request.form.get('tags')

        due_date_str = request.form.get(
            'due_date'
        )


        due_date = None


        if due_date_str:

            try:

                due_date = datetime.strptime(
                    due_date_str,
                    '%Y-%m-%dT%H:%M'
                )

            except ValueError:

                pass



        image_filename = None


        if 'image_file' in request.files:

            file = request.files['image_file']


            if file and file.filename != '':

                filename = secure_filename(
                    file.filename
                )


                timestamp = datetime.now().strftime(
                    '%Y%m%d%H%M%S_'
                )


                image_filename = (
                    timestamp +
                    filename
                )


                save_path = os.path.join(
                    current_app.config['UPLOAD_FOLDER'],
                    image_filename
                )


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


        flash(
            '문제가 등록되었습니다.',
            'success'
        )


        return redirect(
            url_for(
                'problems.detail',
                problem_id=problem.id
            )
        )


    return render_template(
        'admin/create_problem.html'
    )



# ==================================
# 제출 목록
# ==================================

@admin_bp.route('/submissions')
@login_required
@admin_required
def submissions():

    submissions = (
        Submission.query
        .order_by(
            Submission.created_at.desc()
        )
        .all()
    )


    return render_template(
        'admin/submissions.html',
        submissions=submissions
    )



# ==================================
# 제출 상세
# ==================================

@admin_bp.route(
    '/submissions/<int:submission_id>'
)
@login_required
@admin_required
def submission_detail(submission_id):

    submission = Submission.query.get_or_404(
        submission_id
    )


    return render_template(
        'admin/submission_detail.html',
        submission=submission
    )



# ==================================
# 제출 채점
# ==================================

@admin_bp.route(
    '/submissions/<int:submission_id>/grade',
    methods=['POST']
)
@login_required
@admin_required
def grade_submission(submission_id):


    submission = Submission.query.get_or_404(
        submission_id
    )


    status = request.form.get(
        'status'
    )


    if status not in [
        'CORRECT',
        'WRONG'
    ]:

        flash(
            '잘못된 채점 결과입니다.',
            'danger'
        )

        return redirect(
            url_for(
                'admin.submissions'
            )
        )



    # 이미 채점된 제출 방지

    if submission.status != 'WAITING':

        flash(
            '이미 채점된 제출입니다.',
            'warning'
        )

        return redirect(
            url_for(
                'admin.submissions'
            )
        )



    user = submission.user

    problem = submission.problem



    # ==============================
    # Rating 변경 기록
    # ==============================

    before_rating = user.rating



    change = calculate_elo_change(

        before_rating,

        problem.difficulty,

        status

    )


    user.rating += change



    # RatingHistory 저장

    history = RatingHistory(

        user_id=user.id,

        submission_id=submission.id,

        before_rating=before_rating,

        change=change,

        after_rating=user.rating

    )


    db.session.add(history)



    # ==============================
    # 제출 정보 저장
    # ==============================

    submission.status = status


    submission.grader_id = current_user.id


    submission.graded_at = datetime.utcnow()



    db.session.commit()



    flash(
        f'채점 완료! Rating 변화 {change:+d}',
        'success'
    )



    return redirect(
        url_for(
            'admin.submissions'
        )
    )