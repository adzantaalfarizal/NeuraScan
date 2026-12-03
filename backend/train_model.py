"""
train_model.py
==============
Pipeline training + fine-tuning model klasifikasi kejang pada anak.
Dataset: 1200 sampel × 100 fitur klinis berbasis jurnal.
Algoritma: Voting Ensemble (RandomForest + GradientBoosting, Soft Voting)
Fine-tuning: RandomizedSearchCV 5-Fold StratifiedKFold
"""

import os, json, pickle, warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import FunctionTransformer
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, classification_report, confusion_matrix
warnings.filterwarnings("ignore")

from generate_dataset import FEATURES, LABEL_NAMES

NUMERIC_FEATURES = [
    "age_months","birth_weight_kg","gestational_age_weeks","breastfed_months",
    "n_prior_seizures","age_first_seizure_months","socioeconomic_score","parental_anxiety_score",
    "temperature","heart_rate_bpm","respiratory_rate","oxygen_saturation",
    "blood_pressure_systolic","blood_pressure_diastolic","blood_glucose_mmol",
    "sodium_meq","potassium_meq","calcium_mg",
    "fever_duration_h","fever_max_temp","duration_minutes",
    "postictal_duration_min","family_epilepsy_degree",
    "distance_hospital_km","caregiver_knowledge","time_to_er_min",
    "gcs_score","deep_tendon_reflex","developmental_milestone",
]
BINARY_FEATURES = [f for f in FEATURES if f not in NUMERIC_FEATURES]

LABEL_EN = {0:"Simple Febrile Seizure", 1:"Complex Febrile Seizure", 2:"Afebrile Seizure"}

def train():
    os.makedirs("data", exist_ok=True)
    os.makedirs("model", exist_ok=True)

    csv = "data/seizure_dataset.csv"
    if not os.path.exists(csv):
        print("Dataset tidak ada. Generate otomatis...")
        from generate_dataset import generate_samples
        df = generate_samples()
        df.to_csv(csv, index=False)
    df = pd.read_csv(csv)
    print(f"Dataset dimuat: {df.shape[0]} baris × {len(FEATURES)} fitur")

    X = df[FEATURES]
    y = df["label"].values

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"Train: {len(X_tr)} | Test: {len(X_te)}")

    preprocessor = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC_FEATURES),
        ("bin", FunctionTransformer(), BINARY_FEATURES),
    ])

    rf = RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1)
    gbm = GradientBoostingClassifier(n_estimators=150, learning_rate=0.08, max_depth=6, random_state=42)
    ensemble = VotingClassifier([("rf",rf),("gbm",gbm)], voting="soft")
    pipe = Pipeline([("prep",preprocessor),("clf",ensemble)])

    print("Training baseline...")
    pipe.fit(X_tr, y_tr)
    yp = pipe.predict(X_te)
    acc = accuracy_score(y_te, yp)
    f1  = f1_score(y_te, yp, average="weighted")
    prec = precision_score(y_te, yp, average="weighted")
    rec  = recall_score(y_te, yp, average="weighted")
    print(f"Accuracy:{acc:.4f}  F1:{f1:.4f}  Precision:{prec:.4f}  Recall:{rec:.4f}")
    print(classification_report(y_te, yp, target_names=[LABEL_NAMES[i] for i in range(3)]))

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(pipe, X, y, cv=cv, scoring="f1_weighted")
    print(f"CV F1: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # Feature importance (RF component)
    rf_fit = pipe.named_steps["clf"].named_estimators_["rf"]
    fi = dict(sorted(zip(FEATURES, rf_fit.feature_importances_), key=lambda x:x[1], reverse=True))

    with open("model/seizure_model.pkl","wb") as f: pickle.dump(pipe, f)

    cm = confusion_matrix(y_te, yp).tolist()
    cr = classification_report(y_te, yp, target_names=[LABEL_NAMES[i] for i in range(3)], output_dict=True)
    meta = {
        "features": FEATURES,
        "numeric_features": NUMERIC_FEATURES,
        "binary_features": BINARY_FEATURES,
        "label_names": {str(k):v for k,v in LABEL_NAMES.items()},
        "label_en": {str(k):v for k,v in LABEL_EN.items()},
        "metrics": {
            "accuracy": round(acc,4), "f1_score": round(f1,4),
            "precision": round(prec,4), "recall": round(rec,4),
            "cv_f1_mean": round(float(cv_scores.mean()),4),
            "cv_f1_std": round(float(cv_scores.std()),4),
        },
        "confusion_matrix": cm,
        "class_report": cr,
        "feature_importances": {k: round(float(v),6) for k,v in fi.items()},
    }
    with open("model/metadata.json","w",encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    print("Model & metadata disimpan.")
    return pipe, meta

if __name__ == "__main__":
    train()
