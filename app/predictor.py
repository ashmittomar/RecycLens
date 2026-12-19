
import numpy as np
import tensorflow as tf

from pathlib import Path


# ----------------------------------
# PROJECT CONFIGURATION
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "checkpoints"
    / "efficientnetb0_best.keras"
)

CLASS_NAMES = [
    "Cardboard",
    "Food Organics",
    "Glass",
    "Metal",
    "Miscellaneous Trash",
    "Paper",
    "Plastic",
    "Textile Trash",
    "Vegetation"
]

IMG_SIZE = (224, 224)

# Informational threshold, not a calibrated probability
CONFIDENCE_THRESHOLD = 60.0


# ----------------------------------
# LOAD TRAINED MODEL
# ----------------------------------

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Model checkpoint not found: {MODEL_PATH}"
    )

model = tf.keras.models.load_model(MODEL_PATH)

if model.output_shape[-1] != len(CLASS_NAMES):
    raise ValueError(
        "Model output does not match the number of classes."
    )

print("RecycLens EfficientNetB0 loaded successfully!")


# ----------------------------------
# IMAGE PREDICTION FUNCTION
# ----------------------------------

def predict_waste(image_path):

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    try:
        image = tf.keras.utils.load_img(
            image_path,
            target_size=IMG_SIZE,
            color_mode="rgb"
        )

        image_array = tf.keras.utils.img_to_array(image)
        image_array = np.expand_dims(image_array, axis=0)

        predictions = model.predict(
            image_array,
            verbose=0
        )[0]

    except Exception as error:
        raise ValueError(
            f"Unable to process image: {error}"
        ) from error

    if (
        predictions.ndim != 1
        or len(predictions) != len(CLASS_NAMES)
        or not np.all(np.isfinite(predictions))
    ):
        raise ValueError("Invalid model prediction output.")

    predicted_index = int(np.argmax(predictions))

    predicted_class = CLASS_NAMES[predicted_index]

    confidence = float(predictions[predicted_index]) * 100

    top_indices = np.argsort(predictions)[::-1][:3]

    top_predictions = [
        {
            "category": CLASS_NAMES[index],
            "confidence": round(
                float(predictions[index]) * 100, 2
            )
        }
        for index in top_indices
    ]

    status = (
        "high_confidence"
        if confidence >= CONFIDENCE_THRESHOLD
        else "low_confidence"
    )

    return {
        "category": predicted_class,
        "confidence": round(confidence, 2),
        "top_predictions": top_predictions,
        "status": status
    }
