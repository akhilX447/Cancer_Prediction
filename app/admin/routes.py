from flask import render_template, current_app
from flask_login import login_required

from . import admin_bp
from ..models import User, Prediction
from ..utils.auth import roles_required
from ..utils.model import load_model


@admin_bp.route("/")
@login_required
@roles_required("admin")
def overview():
    model, meta = load_model(
        current_app.config["MODEL_PATH"],
        current_app.config["MODEL_META_PATH"],
    )
    return render_template(
        "admin/overview.html",
        model_ready=model is not None,
        meta=meta,
        user_count=User.query.count(),
        prediction_count=Prediction.query.count(),
    )
