from flask import render_template, current_app
from flask_login import login_required, current_user

from . import main_bp
from ..models import Prediction
from ..utils.model import load_model


@main_bp.route("/")
def home():
    return render_template("home.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    model, meta = load_model(
        current_app.config["MODEL_PATH"],
        current_app.config["MODEL_META_PATH"],
    )
    predictions = (
        Prediction.query.filter_by(user_id=current_user.id)
        .order_by(Prediction.created_at.desc())
        .limit(10)
        .all()
    )
    return render_template(
        "dashboard.html",
        model_ready=model is not None,
        meta=meta,
        predictions=predictions,
    )
