
import os
import joblib
import numpy as np
import pandas as pd


# ==========================================
# MODEL PATHS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Email models are stored inside models/models/
EMAIL_DIR = os.path.join(BASE_DIR, "models", "models")

# URL models are stored inside models/
URL_DIR = os.path.join(BASE_DIR, "models")


# ==========================================
# LOAD EMAIL MODELS
# ==========================================

email_vectorizer = joblib.load(
    os.path.join(EMAIL_DIR, "email_vectorizer.pkl")
)

email_models = {
    "Logistic Regression": joblib.load(
        os.path.join(EMAIL_DIR, "logistic_regression_email.pkl")
    ),
    "Naive Bayes": joblib.load(
        os.path.join(EMAIL_DIR, "naive_bayes_email.pkl")
    ),
    "Random Forest": joblib.load(
        os.path.join(EMAIL_DIR, "random_forest_email.pkl")
    ),
}


# ==========================================
# LOAD URL MODEL
# ==========================================

url_models = {
    "Random Forest": joblib.load(
        os.path.join(URL_DIR, "random_forest_url.pkl")
    )
}


# These columns must remain in the same order
# used when training the URL model.
URL_FEATURE_COLUMNS = [
    "url_length",
    "valid_url",
    "at_symbol",
    "sensitive_words_count",
    "path_length",
    "isHttps",
    "nb_dots",
    "nb_hyphens",
    "nb_and",
    "nb_or",
    "nb_www",
    "nb_com",
    "nb_underscore",
]


# ==========================================
# EMAIL PREDICTION
# ==========================================

def predict_email(subject, body):
    """
    Predict whether an email is phishing or legitimate
    using Logistic Regression, Naive Bayes and Random Forest.
    """

    email_text = f"{subject or ''} {body or ''}".strip()

    if not email_text:
        raise ValueError("Please enter an email subject or body.")

    transformed_email = email_vectorizer.transform([email_text])

    results = {}

    for name, model in email_models.items():

        prediction = model.predict(transformed_email)[0]

        confidence = None

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(transformed_email)[0]
            classes = list(model.classes_)

            predicted_index = classes.index(prediction)
            confidence = round(
                float(probabilities[predicted_index]) * 100, 2
            )

        # Email dataset: 1 = phishing, 0 = legitimate
        if str(prediction) == "1":
            label = "Phishing Email"
        else:
            label = "Legitimate Email"

        results[name] = {
            "prediction": label,
            "confidence": confidence,
        }

    return results


# ==========================================
# URL PREDICTION
# ==========================================

def predict_url(url):
    """
    Predict whether a URL is phishing or legitimate
    using the trained Random Forest URL model.
    """

    from detector.ml.url_features import extract_features

    url = (url or "").strip()

    if not url:
        raise ValueError("Please enter a URL to scan.")

    # Add a scheme when the user enters a bare domain.
    # This makes feature extraction consistent for inputs
    # such as www.example.com.
    url_for_features = url

    if not url_for_features.startswith(("http://", "https://")):
        url_for_features = "https://" + url_for_features

    # Extract the 13 features expected by the model.
    feature_values = extract_features(url_for_features)

    if len(feature_values) != len(URL_FEATURE_COLUMNS):
        raise ValueError(
            "URL feature extraction returned an unexpected number "
            "of features. Expected 13 features."
        )

    X = pd.DataFrame(
        [feature_values],
        columns=URL_FEATURE_COLUMNS
    )

    model = url_models["Random Forest"]

    prediction = int(model.predict(X)[0])

    confidence = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X)[0]
        classes = list(model.classes_)

        predicted_index = classes.index(prediction)

        confidence = round(
            float(probabilities[predicted_index]) * 100, 2
        )

    # Kaggle dataset description:
    # 0 = Phishing URL
    # 1 = Legitimate URL
    if prediction == 0:
        label = "Phishing URL"
    else:
        label = "Legitimate URL"

    # Diagnostic information appears in the VS Code terminal.
    print("\n===================================")
    print("URL BEING TESTED:", url)
    print("GENERATED FEATURES:")
    print(X.to_string(index=False))
    print("RAW MODEL PREDICTION:", prediction)
    print("CLASS LABEL:", label)
    print("CONFIDENCE:", confidence)
    print("===================================\n")

    return prediction, confidence
