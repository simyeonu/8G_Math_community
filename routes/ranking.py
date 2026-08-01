from flask import Blueprint

ranking_bp = Blueprint('ranking', __name__, url_prefix='/ranking')

@ranking_bp.route('/')
def ranking():
    return "<h1>Elo 랭킹 (Phase 7에서 구현 예정)</h1>"