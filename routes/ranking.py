from flask import Blueprint, render_template
from flask_login import login_required, current_user

from models import User


ranking_bp = Blueprint(
    'ranking',
    __name__,
    url_prefix='/ranking'
)



# ==================================
# Rating 등급 계산
# ==================================

def get_rank_tier(rating):

    if rating >= 2000:
        return "Diamond"

    elif rating >= 1600:
        return "Platinum"

    elif rating >= 1300:
        return "Gold"

    elif rating >= 1000:
        return "Silver"

    else:
        return "Bronze"



# ==================================
# 랭킹 페이지
# ==================================

@ranking_bp.route('/')
@login_required
def ranking():

    users = (
        User.query
        .order_by(
            User.rating.desc()
        )
        .all()
    )


    ranking_data = []


    for index, user in enumerate(users, start=1):

        ranking_data.append({

            "rank": index,

            "user": user,

            "tier": get_rank_tier(
                user.rating
            )

        })



    # 현재 사용자 순위 계산

    my_rank = None


    for data in ranking_data:

        if data["user"].id == current_user.id:

            my_rank = data["rank"]

            break



    return render_template(

        'ranking.html',

        rankings=ranking_data,

        my_rank=my_rank,

        total_users=len(users)

    )