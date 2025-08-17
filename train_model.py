import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

try:
    from imblearn.over_sampling import SMOTE
except ImportError as exc:
    raise SystemExit(
        "imbalanced-learn is not installed. Please run: pip install imbalanced-learn"
    ) from exc


def load_dataset(csv_path: str) -> pd.DataFrame:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset not found at: {csv_path}")
    return pd.read_csv(csv_path)


def train_random_forest_model(df: pd.DataFrame) -> tuple[RandomForestClassifier, pd.DataFrame]:
    if "Class" not in df.columns:
        raise ValueError("Input CSV must contain a 'Class' target column.")

    features = df.drop("Class", axis=1)
    target = df["Class"]

    X_train, X_test, y_train, y_test = train_test_split(
        features, target, test_size=0.2, random_state=42, stratify=target
    )

    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train, y_train)

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train_resampled, y_train_resampled)

    y_pred = model.predict(X_test)
    y_pred_prob = model.predict_proba(X_test)[:, 1]

    report = {
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(y_test, y_pred),
        "roc_auc": float(roc_auc_score(y_test, y_pred_prob)),
    }
    return model, report


def main() -> None:
    csv_path = os.path.join(os.getcwd(), "creditcard.csv")
    print(f"Loading dataset from: {csv_path}")
    df = load_dataset(csv_path)

    print("Training RandomForest model with SMOTE...")
    model, metrics = train_random_forest_model(df)

    os.makedirs("models", exist_ok=True)
    model_path = os.path.join("models", "random_forest_fraud.pkl")
    joblib.dump(model, model_path)

    print("Model saved to:", model_path)
    print("\nMetrics:")
    print("Confusion Matrix:", metrics["confusion_matrix"]) 
    print(metrics["classification_report"])  # Already formatted string
    print("ROC-AUC:", metrics["roc_auc"])


if __name__ == "__main__":
    main()


