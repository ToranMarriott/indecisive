from flask import Blueprint

recommendations_bp = Blueprint("recommendations", __name__)

@recommendations_bp.post("/recommendations")
def recommendations():
    return {"recipes": []}