
import os
import uuid
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)
from werkzeug.utils import secure_filename

from app.predictor import predict_waste
from app.recommendations import get_recommendation


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent

# Vercel provides writable temporary storage through /tmp
if os.environ.get("VERCEL"):
    UPLOAD_FOLDER = Path("/tmp/recyclens_uploads")
else:
    UPLOAD_FOLDER = Path(__file__).resolve().parent / "static" / "uploads"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "recyclens-development-key-change-before-deployment"
)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

CONFIDENCE_THRESHOLD = 60.0


# --------------------------------------------------
# HELPER FUNCTION: CHECK FILE EXTENSION
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


# --------------------------------------------------
# IMAGE UPLOAD AND PREDICTION
# --------------------------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    # Check whether the user selected a file
    if "image" not in request.files:
        flash("Please select an image before analysing.")
        return redirect(url_for("index"))

    file = request.files["image"]

    # Check for an empty selection
    if file.filename == "":
        flash("No image selected. Please choose an image.")
        return redirect(url_for("index"))

    # Validate the file extension
    if not allowed_file(file.filename):
        flash("Invalid file type. Upload a JPG, JPEG or PNG image.")
        return redirect(url_for("index"))

    # Create a unique and safe filename
    original_filename = secure_filename(file.filename)

    extension = original_filename.rsplit(".", 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    image_path = UPLOAD_FOLDER / unique_filename

    try:
        # Save uploaded image
        file.save(image_path)

        # Run the trained EfficientNetB0 model
        prediction = predict_waste(str(image_path))

        predicted_category = prediction["category"]
        confidence = prediction["confidence"]

        # Get disposal recommendation
        recommendation = get_recommendation(predicted_category, confidence)

        # Warn users about uncertain predictions
        low_confidence = confidence < CONFIDENCE_THRESHOLD

        if low_confidence:
            recommendation = recommendation.copy()
            recommendation["status"] = "Low Confidence - Verify Manually"
            recommendation["status_type"] = "conditional"
            recommendation["caution"] = (
                "The model is not sufficiently confident in this prediction. "
                "Check the material manually before deciding how to dispose of it. "
                + recommendation["caution"]
            )

        # Image URL for displaying the uploaded image
        image_url = url_for(
            "static",
            filename=f"uploads/{unique_filename}"
        )

        # Display result page
        return render_template(
            "result.html",
            category=predicted_category,
            confidence=confidence,
            top_predictions=prediction["top_predictions"],
            recommendation=recommendation,
            image_url=image_url,
            low_confidence=low_confidence
        )

    except Exception:
        app.logger.exception("Image prediction failed")

        # Remove the uploaded image if prediction fails
        if image_path.exists():
            image_path.unlink()

        flash(
            "Something went wrong while analysing the image. "
            "Please try another image."
        )
        return redirect(url_for("index"))


# --------------------------------------------------
# FILE SIZE ERROR HANDLER
# --------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):
    flash("Image is too large. Maximum allowed size is 8 MB.")
    return redirect(url_for("index"))


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
