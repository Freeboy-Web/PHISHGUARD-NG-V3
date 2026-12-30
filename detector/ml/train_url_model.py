
import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

from detector.ml.url_features import (
    extract_features,
    FEATURE_COLUMNS,
)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

# The new dataset must contain actual URLs and labels.
DATASET_PATH = r"Dataset\Raw\url_dataset.csv"

URL_COLUMN = "url"
LABEL_COLUMN = "target"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}\n"
        "Set DATASET_PATH to your raw URL dataset."
    )

df = pd.read_csv(DATASET_PATH)

if URL_COLUMN not in df.columns:
    raise ValueError(
        f"Missing URL column '{URL_COLUMN}'. "
        f"Available columns: {df.columns.tolist()}"
    )

if LABEL_COLUMN not in df.columns:
    raise ValueError(
        f"Missing label column '{LABEL_COLUMN}'. "
        f"Available columns: {df.columns.tolist()}"
    )

df = df[[URL_COLUMN, LABEL_COLUMN]].dropna()
df[URL_COLUMN] = df[URL_COLUMN].astype(str).str.strip()
df = df[df[URL_COLUMN] != ""]

# Expected labels: 0 = legitimate, 1 = phishing.
df[LABEL_COLUMN] = pd.to_numeric(
    df[LABEL_COLUMN], errors="raise"
).astype(int)

if not set(df[LABEL_COLUMN].unique()).issubset({0, 1}):
    raise ValueError(
        "Labels must be numeric: 0 = legitimate, 1 = phishing."
    )

if df[LABEL_COLUMN].nunique() != 2:
    raise ValueError("Dataset must contain both classes.")

# Remove duplicate URLs to reduce train/test leakage.
df[URL_COLUMN] = df[URL_COLUMN].str.lower()
df = df.drop_duplicates(subset=URL_COLUMN)

print("Dataset size:", len(df))
print("Class distribution:")
print(df[LABEL_COLUMN].value_counts())

# --------------------------------------------------
# EXTRACT FEATURES USING THE SAME FUNCTION
# USED BY THE LIVE SCANNER
# --------------------------------------------------

X = pd.DataFrame(
    df[URL_COLUMN].apply(extract_features).tolist(),
    columns=FEATURE_COLUMNS,
)

y = df[LABEL_COLUMN]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

# --------------------------------------------------
# TRAIN MODEL
# --------------------------------------------------

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1,
)

model.fit(X_train, y_train)

# --------------------------------------------------
# EVALUATE MODEL
# --------------------------------------------------

predictions = model.predict(X_test)

print("\nAccuracy:", round(accuracy_score(y_test, predictions), 4))
print("\nClassification report:")
print(
    classification_report(
        y_test,
        predictions,
        target_names=["Legitimate", "Phishing"],
        zero_division=0,
    )
)

print("Confusion matrix:")
print(confusion_matrix(y_test, predictions))

# --------------------------------------------------
# SAVE MODEL AND FEATURE ORDER
# --------------------------------------------------

os.makedirs(MODEL_DIR, exist_ok=True)

model_path = os.path.join(MODEL_DIR, "random_forest_url.pkl")
columns_path = os.path.join(MODEL_DIR, "url_feature_columns.pkl")

joblib.dump(model, model_path)
joblib.dump(FEATURE_COLUMNS, columns_path)

print("\nTraining complete.")
print("Model saved to:", model_path)
print("Feature order saved to:", columns_path)
