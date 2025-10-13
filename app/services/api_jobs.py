from flask import request
from sqlalchemy import select

from app.db_models.models import User, db

def check_api():
    api_header = request.headers.get("api-key")
    if not api_header:
        return None

    stmt = select(User).filter_by(api=api_header)

    user = db.session.execute(stmt).scalar_one_or_none()

    if not user:
        return None

    return user.id