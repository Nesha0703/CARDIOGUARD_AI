"""
CVD Prediction Model Training Pipeline
Trains CatBoost Classifier on the UCI Heart Disease dataset.
"""

import os
import json
import warnings
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from catboost import CatBoostClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix,
)

warnings.filterwarnings("ignore")

# Feature definitions matching UCI Heart Disease dataset
NUMERIC_FEATURES = ["age", "trestbps", "chol", "thalach", "oldpeak"]
CATEGORICAL_FEATURES = ["sex", "cp", "fbs", "restecg", "exang", "slope", "ca", "thal"]
TARGET = "target"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")


def load_data():
    """Load and validate the heart disease dataset."""
    data_path = os.path.join(DATA_DIR, "heart.csv")
    df = pd.read_csv(data_path)

    print(f"Dataset loaded: {df.shape[0]} records, {df.shape[1]} columns")
    print(f"Target distribution:\n{df[TARGET].value_counts()}")
    print(f"Missing values:\n{df.isnull().sum()}")

    return df


def build_preprocessor():
    """Build the preprocessing pipeline with ColumnTransformer."""
    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ]
    )

    return preprocessor


def build_catboost_model(preprocessor):
    """Build the CatBoost classifier pipeline."""
    model = Pipeline(
        [
            ("preprocessor", preprocessor),
            (
                "classifier",
                CatBoostClassifier(
                    iterations=300,
                    learning_rate=0.05,
                    depth=4,
                    l2_leaf_reg=3,
                    random_seed=42,
                    verbose=0,
                    auto_class_weights="Balanced",
                ),
            ),
        ]
    )
    return model


def evaluate_model(model, X_test, y_test, model_name="catboost"):
    """Evaluate a trained model and return metrics."""
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1_score": round(f1_score(y_test, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_test, y_prob), 4),
    }

    cm = confusion_matrix(y_test, y_pred)
    metrics["confusion_matrix"] = cm.tolist()

    print(f"\n{'='*50}")
    print(f"Model: {model_name}")
    print(f"{'='*50}")
    print(f"Accuracy:  {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall:    {metrics['recall']:.4f}")
    print(f"F1 Score:  {metrics['f1_score']:.4f}")
    print(f"ROC AUC:   {metrics['roc_auc']:.4f}")
    print(f"Confusion Matrix:\n{cm}")

    return metrics


def get_feature_importance(model, preprocessor, X_train):
    """Extract feature importance from the model."""
    try:
        # Get feature names after preprocessing
        preprocessor_fitted = model.named_steps["preprocessor"]
        feature_names = preprocessor_fitted.get_feature_names_out()

        classifier = model.named_steps["classifier"]

        if hasattr(classifier, "feature_importances_"):
            importances = classifier.feature_importances_
        elif hasattr(classifier, "get_feature_importance"):
            importances = classifier.get_feature_importance()
        elif hasattr(classifier, "coef_"):
            importances = np.abs(classifier.coef_[0])
        else:
            return {}

        # Map back to original features for readability
        feature_importance = {}
        for name, imp in zip(feature_names, importances):
            # Clean up feature names
            clean_name = name.replace("num__", "").replace("cat__", "")
            feature_importance[clean_name] = round(float(imp), 4)

        # Sort by importance
        feature_importance = dict(
            sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
        )

        return feature_importance

    except Exception as e:
        print(f"Could not extract feature importance: {e}")
        return {}


def train():
    """Main training pipeline for CatBoost."""
    print("=" * 60)
    print("CVD PREDICTION MODEL TRAINING PIPELINE (CATBOOST ONLY)")
    print("=" * 60)

    # Load data
    df = load_data()
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df[TARGET]

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\nTrain set: {X_train.shape[0]} samples")
    print(f"Test set:  {X_test.shape[0]} samples")

    # Build preprocessor and CatBoost model
    preprocessor = build_preprocessor()
    model = build_catboost_model(preprocessor)

    # Cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="accuracy")
    print(f"\nCatBoost 5-Fold CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

    # Train on full training set
    model.fit(X_train, y_train)

    # Evaluate
    metrics = evaluate_model(model, X_test, y_test, "catboost")
    metrics["cv_accuracy_mean"] = round(cv_scores.mean(), 4)
    metrics["cv_accuracy_std"] = round(cv_scores.std(), 4)

    all_metrics = {"catboost": metrics}

    # Extract feature importance
    feature_importance = get_feature_importance(model, preprocessor, X_train)

    print(f"\n>>> DEPLOYED MODEL: CatBoost Classifier")
    print(f"    Accuracy:  {metrics['accuracy']:.4f}")
    print(f"    Recall:    {metrics['recall']:.4f}")
    print(f"    F1-Score:  {metrics['f1_score']:.4f}")
    print(f"    ROC-AUC:   {metrics['roc_auc']:.4f}")

    # Save model and metrics
    os.makedirs(MODELS_DIR, exist_ok=True)

    model_path = os.path.join(MODELS_DIR, "cvd_model.pkl")
    joblib.dump(model, model_path)
    print(f"\nModel saved: {model_path}")

    # Also save the individual model (CatBoost)
    best_individual_path = os.path.join(MODELS_DIR, "cvd_model_individual.pkl")
    joblib.dump(model, best_individual_path)
    print(f"Individual Model saved: {best_individual_path}")

    # Save metrics
    output_metrics = {
        "deployed_model": "catboost",
        "training_date": pd.Timestamp.now().isoformat(),
        "dataset_size": len(df),
        "train_size": len(X_train),
        "test_size": len(X_test),
        "features": NUMERIC_FEATURES + CATEGORICAL_FEATURES,
        "feature_importance": feature_importance,
        "model_metrics": all_metrics,
    }

    metrics_path = os.path.join(MODELS_DIR, "model_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(output_metrics, f, indent=2)
    print(f"Metrics saved: {metrics_path}")

    print("\n" + "=" * 60)
    print("TRAINING COMPLETE - CATBOOST DEPLOYED")
    print("=" * 60)

    return model, output_metrics


if __name__ == "__main__":
    train()
