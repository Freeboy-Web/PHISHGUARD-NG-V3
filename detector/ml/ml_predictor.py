import os
import joblib


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")


# Email model paths
EMAIL_MODEL_DIR = os.path.join(
    MODEL_DIR,
    "models"
)


email_vectorizer = joblib.load(
    os.path.join(
        EMAIL_MODEL_DIR,
        "email_vectorizer.pkl"
    )
)


email_model = joblib.load(
    os.path.join(
        EMAIL_MODEL_DIR,
        "logistic_regression_email.pkl"
    )
)


# URL model

url_model = joblib.load(
    os.path.join(
        MODEL_DIR,
        "random_forest_url.pkl"
    )
)


def predict_email(email_text):

    transformed = email_vectorizer.transform(
        [email_text]
    )

    prediction = email_model.predict(
        transformed
    )

    probability = email_model.predict_proba(
        transformed
    )

    confidence = max(probability[0])


    return {
        "prediction": prediction[0],
        "confidence": round(
            float(confidence),
            2
        )
    }



def predict_url(url_features):

    prediction = url_model.predict(
        [url_features]
    )


    probability = url_model.predict_proba(
        [url_features]
    )


    confidence = max(probability[0])


    return {
        "prediction": prediction[0],
        "confidence": round(
            float(confidence),
            2
        )
    }