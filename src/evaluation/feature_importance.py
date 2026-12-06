import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.inspection import permutation_importance
from sklearn.pipeline import Pipeline
from sklearn.metrics import f1_score

from src.features.prepare import load_feature_split
from src.models import data, logistic_regression, tune_baselines, random_forest, xgboost_model
from src.evaluation.testing_models import prepare_final_data

root = Path(__file__).resolve().parents[2]

def calculate_permutation_importance(root, models, inputs, scoring="f1_macro", n_repeats=10, model_type=None):
    root = Path(root)
    X_test, y_test, _ = load_feature_split(root, "test")
    results = {}
    for configuration, model in models.items():
        pipeline = Pipeline([
            ("preprocessor", inputs[configuration]["preprocessor"]),
            ("model", model)
        ])
        if model_type == "xgboost":
            def predict_labels(estimator, X):
                predictions = estimator.predict(X)
                int_to_label = {
                    0: "low",
                    1: "moderate",
                    2: "high"
                }
                return np.array([
                    int_to_label[int(prediction)]
                    for prediction in predictions
                ])

            importance = permutation_importance(
                pipeline,
                X_test,
                y_test,
                scoring=lambda estimator, X, y: f1_score(
                    y,
                    predict_labels(estimator, X),
                    average="macro"
                ),
                n_repeats=n_repeats,
                random_state=42,
                n_jobs=1
            )

        else:
            importance = permutation_importance(
                pipeline,
                X_test,
                y_test,
                scoring=scoring,
                n_repeats=n_repeats,
                random_state=42,
                n_jobs=1
            )

        results[configuration] = pd.DataFrame({
            "feature": X_test.columns,
            "importance_mean": importance.importances_mean,
            "importance_std": importance.importances_std
        }).sort_values(
            "importance_mean",
            ascending=False
        )

    return results

def save_permutation_importance(root, importance, model_name):
    root = Path(root)
    output_folder = root / "src" / "evaluation" / "feature_importance" / model_name
    output_folder.mkdir(parents=True, exist_ok=True)
    for configuration, importance_df in importance.items():
        importance_df.to_csv(
            output_folder / f"{configuration}.csv",
            index=False
        )

inputs = prepare_final_data(root)
tuned_inputs = data.load_baseline_inputs(root)

#Logistic Regression Permutation Importance
#Untuned
logistic_models = logistic_regression.fit_final_logistic_models(inputs, C=1.0, class_weight=None)
logistic_untuned_importance = calculate_permutation_importance(root, logistic_models, inputs)

#Tuned
tuned = tune_baselines.tune_baselines(tuned_inputs)
logistic_tuned_models = tune_baselines.fit_final_tuned_models(inputs, tuned)
logistic_tuned_importance = calculate_permutation_importance(root, logistic_tuned_models, inputs)

#Random Forest Permutation Importance
#Untuned
random_forest_models = random_forest.fit_final_random_forest_models(inputs)
random_forest_untuned_importance = calculate_permutation_importance(root, random_forest_models, inputs)

#Tuned
rf_tuning = random_forest.tune_random_forest(tuned_inputs)
random_forest_tuned_models = random_forest.fit_final_tuned_random_forest_models(inputs, rf_tuning)
random_forest_tuned_importance = calculate_permutation_importance(root, random_forest_tuned_models, inputs)


#XGBoost Permutation Importance
#Untuned
xgboost_models = xgboost_model.fit_final_xgboost_models(inputs)
xgboost_untuned_importance = calculate_permutation_importance(root, xgboost_models, inputs, model_type="xgboost")

#Tuned
xgboost_tuning = xgboost_model.tune_xgboost(tuned_inputs)
xgboost_tuned_models = xgboost_model.fit_final_tuned_xgboost_models(inputs, xgboost_tuning)
xgboost_tuned_importance = calculate_permutation_importance(root, xgboost_tuned_models, inputs, model_type="xgboost")

save_permutation_importance(root, logistic_untuned_importance, "logistic_untuned_importance")
save_permutation_importance(root, logistic_tuned_importance, "logistic_tuned_importance")
save_permutation_importance(root, random_forest_untuned_importance, "random_forest_untuned_importance")
save_permutation_importance(root, random_forest_tuned_importance, "random_forest_tuned_importance")
save_permutation_importance(root, xgboost_untuned_importance, "xgboost_untuned_importance")
save_permutation_importance(root, xgboost_tuned_importance, "xgboost_tuned_importance")