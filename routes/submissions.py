from flask import Blueprint

submissions_bp = Blueprint('submissions', __name__, url_prefix='/submissions')

@submissions_bp.route('/')
def list_submissions():
    return "<h1>풀이 제출 목록 (Phase 4에서 구현 예정)</h1>"