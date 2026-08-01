from flask import Blueprint, render_template
from flask_login import login_required, current_user

from models import RatingHistory


profile_bp = Blueprint(
    'profile',
    __name__,
    url_prefix='/profile'
)



# ==================================
# 내 프로필 페이지
# ==================================

@profile_bp.route('/')
@login_required
def my_profile():

    histories = (
        RatingHistory.query
        .filter_by(
            user_id=current_user.id
        )
        .order_by(
            RatingHistory.created_at.desc()
        )
        .limit(20)
        .all()
    )


    return render_template(
        'profile.html',
        user=current_user,
        histories=histories
    )