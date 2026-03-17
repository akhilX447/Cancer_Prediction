import os
from datetime import datetime

import pandas as pd
from flask import (
    render_template,
    current_app,
    request,
    flash,
    redirect,
    url_for,
    send_from_directory,
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from . import predict_bp
from ..extensions import db
from ..models import Prediction
from ..utils.model import load_model, predict_single, predict_batch


ALLOWED_EXTENSIONS = {"csv"}


def _allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@predict_bp.route("/", methods=["GET", "POST"])
@login_required
def predict():
    model, meta = load_model(
        current_app.config["MODEL_PATH"],
        current_app.config["MODEL_META_PATH"],
    )
    if not model:
        return render_template("predict/form.html", model_ready=False)

    features = meta.get("features", [])
    result = None
    probability = None

    if request.method == "POST":
        payload = {feature: request.form.get(feature) for feature in features}
        label, prob, errors = predict_single(model, meta, payload)
        if errors:
            flash(
                "Please provide numeric values for all required fields.",
                "warning",
            )
        else:
            result = label
            probability = prob
            prediction = Prediction(
                user_id=current_user.id,
                input_data=payload,
                prediction=str(label),
                probability=prob,
            )
            db.session.add(prediction)
            db.session.commit()
            flash("Prediction saved to your dashboard.", "success")

    return render_template(
        "predict/form.html",
        model_ready=True,
        features=features,
        result=result,
        probability=probability,
    )


@predict_bp.route("/batch", methods=["GET", "POST"])
@login_required
def batch():
    model, meta = load_model(
        current_app.config["MODEL_PATH"],
        current_app.config["MODEL_META_PATH"],
    )
    if not model:
        return render_template("predict/batch.html", model_ready=False)

    download_filename = None
    preview_rows = None

    if request.method == "POST":
        if "file" not in request.files:
            flash("Please upload a CSV file.", "warning")
            return redirect(url_for("predict.batch"))

        file = request.files["file"]
        if file.filename == "":
            flash("Please choose a CSV file.", "warning")
            return redirect(url_for("predict.batch"))

        if not _allowed_file(file.filename):
            flash("Only CSV files are supported.", "warning")
            return redirect(url_for("predict.batch"))

        filename = secure_filename(file.filename)
        upload_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        file.save(upload_path)

        try:
            frame = pd.read_csv(upload_path)
            labels, probabilities = predict_batch(model, meta, frame)
            frame["prediction"] = labels
            if probabilities is not None:
                frame["probability"] = probabilities

            exports_dir = os.path.join(current_app.instance_path, "exports")
            os.makedirs(exports_dir, exist_ok=True)
            timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
            download_filename = f"predictions_{current_user.id}_{timestamp}.csv"
            output_path = os.path.join(exports_dir, download_filename)
            frame.to_csv(output_path, index=False)
            preview_rows = frame.head(20).to_dict(orient="records")

            flash("Batch predictions complete. Download the CSV below.", "success")
        except ValueError as exc:
            flash(str(exc), "danger")
        except Exception:
            flash("We could not process that file. Please verify the columns.", "danger")

    return render_template(
        "predict/batch.html",
        model_ready=True,
        download_filename=download_filename,
        preview_rows=preview_rows,
    )


@predict_bp.route("/batch/download/<path:filename>")
@login_required
def download_batch(filename):
    exports_dir = os.path.join(current_app.instance_path, "exports")
    return send_from_directory(exports_dir, filename, as_attachment=True)
