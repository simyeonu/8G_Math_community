from flask import Blueprint, render_template

from models import Submission


submissions_bp = Blueprint(
    'submissions',
    __name__,
    url_prefix='/submissions'
)



# ==================================
# 전체 제출 내역
# ==================================

@submissions_bp.route('/')
def list_submissions():


    submissions = (
        Submission.query
        .order_by(
            Submission.created_at.desc()
        )
        .all()
    )


    return render_template(
        'submissions/list.html',
        submissions=submissions
    )