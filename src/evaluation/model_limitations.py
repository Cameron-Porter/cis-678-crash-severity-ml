import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix

from src.features.prepare import load_feature_split
from src.evaluation.evaluate import LABELS, evaluate_predictions
from pathlib import Path

root = Path(__file__).resolve().parents[2]

def compare_class_distributions(root):
    root = Path(root)
    splits = {}
    for split in ("train", "validation", "test"):
        _, targets, _ = load_feature_split(root, split)
        counts = targets.value_counts().reindex(
            LABELS, fill_value=0
        )
        splits[split] = pd.DataFrame({
            "severity": LABELS,
            "count": counts.values,
            "percentage": (
                counts.values / counts.sum() * 100
            )
        })
    return pd.concat([df.assign(split=split) for split, df in splits.items()], ignore_index=True)

def plot_class_distributions(root):
    root = Path(root)
    splits = {}
    for split in ("train", "validation", "test"):
        _, targets, _ = load_feature_split(root, split)
        counts = (targets.value_counts().reindex(LABELS, fill_value=0))
        splits[split] = counts
    distribution = pd.DataFrame(splits)
    output_folder = root / "src" / "evaluation" / "analysis"
    output_folder.mkdir(parents=True, exist_ok=True)

    # Graph 1: Grouped bar chart
    ax = distribution.plot(kind="bar", figsize=(10, 6), width=0.8)

    ax.set_title("Crash Severity Distribution by Data Split")
    ax.set_xlabel("Crash Severity")
    ax.set_ylabel("Number of Crashes")
    ax.legend(title="Data Split")
    ax.tick_params(axis="x", rotation=0)

    plt.tight_layout()
    plt.savefig(output_folder / "class_distribution_counts.png", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()

    # Graph 2: 100% stacked bar chart
    percentages = distribution.div(distribution.sum(axis=0), axis=1) * 100

    ax = percentages.T.plot(kind="bar", stacked=True, figsize=(10, 6), width=0.7)

    ax.set_title("Crash Severity Percentage by Data Split")
    ax.set_xlabel("Data Split")
    ax.set_ylabel("Percentage of Crashes")
    ax.legend(title="Crash Severity", bbox_to_anchor=(1.02, 1))
    ax.tick_params(axis="x", rotation=0)

    plt.tight_layout()
    plt.savefig(output_folder / "class_distribution_percentages.png", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()

    return distribution, percentages

def plot_high_severity_errors(root, prediction_files):
    root = Path(root)
    results = []
    for model_name, file_path in prediction_files.items():
        predictions = pd.read_csv(file_path)
        high_actual = predictions[predictions["y_true"] == "high"]
        counts = high_actual["y_pred"].value_counts()
        results.append({
            "Model": model_name,
            "Predicted Low": counts.get("low", 0),
            "Predicted Moderate": counts.get("moderate", 0),
            "Predicted High (Correct)": counts.get("high", 0)
        })

    results_df = pd.DataFrame(results).set_index("Model")

    output_folder = root / "src" / "evaluation" / "analysis"
    output_folder.mkdir(parents=True, exist_ok=True)

    ax = results_df.plot(
        kind="bar",
        figsize=(12, 6),
        width=0.8
    )

    ax.set_title("High-Severity Crash Predictions by Model")
    ax.set_xlabel("Model")
    ax.set_ylabel("Number of Crashes")
    ax.legend(title="Prediction")
    ax.tick_params(axis="x", rotation=30)

    plt.tight_layout()
    plt.savefig(
        output_folder / "high_severity_errors.png",
        dpi=300,
        bbox_inches="tight"
    )
    plt.show()
    plt.close()

    return results_df

def analyze_missingness(features):
    missing = pd.DataFrame({
        "feature": features.columns,
        "missing_count": features.isna().sum().values,
        "missing_percentage": (
            features.isna().mean().values * 100
        )
    })

    return missing.sort_values(
        "missing_percentage",
        ascending=False
    )

def compare_numeric_features(development_features, test_features):
    numeric_columns = development_features.select_dtypes(include="number").columns
    rows = []
    for column in numeric_columns:
        rows.append({
            "feature": column,
            "development_mean": development_features[column].mean(),
            "test_mean": test_features[column].mean(),
            "development_median": development_features[column].median(),
            "test_median": test_features[column].median()
        })

    return pd.DataFrame(rows)

def analyze_misclassified_classes(prediction_files):
    results = []
    for model_name, file_path in prediction_files.items():
        predictions = pd.read_csv(file_path)

        misclassified = predictions[
            predictions["y_true"] != predictions["y_pred"]
        ]
        counts = pd.crosstab(misclassified["y_true"], misclassified["y_pred"]).reindex(index=LABELS, columns=LABELS, fill_value=0)

        for actual in LABELS:
            for predicted in LABELS:
                if actual != predicted:
                    results.append({"model": model_name, "actual_class": actual, "predicted_class": predicted, "count": counts.loc[actual, predicted]})

    return pd.DataFrame(results)

def plot_misclassification_heatmaps(prediction_files, root):
    output_folder = root / "src" / "evaluation" / "analysis"
    output_folder.mkdir(parents=True, exist_ok=True)

    for model_name, file_path in prediction_files.items():
        predictions = pd.read_csv(file_path)

        matrix = confusion_matrix(predictions["y_true"], predictions["y_pred"], labels=LABELS)
        plt.figure(figsize=(7, 5))
        sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", xticklabels=LABELS, yticklabels=LABELS)
        plt.title(f"Confusion Matrix: {model_name}")
        plt.xlabel("Predicted Severity")
        plt.ylabel("Actual Severity")
        plt.tight_layout()

        filename = (model_name.lower().replace(" ", "_").replace("(", "").replace(")", "")+ "_confusion_matrix.png")
        plt.savefig(output_folder / filename, dpi=300, bbox_inches="tight")

        plt.show()
        plt.close()

#Features 2020-2023 used for development
train_features, train_targets, _ = load_feature_split(
    root, "train"
)

validation_features, validation_targets, _ = load_feature_split(
    root, "validation"
)

#Test Features
test_features, test_targets, _ = load_feature_split(
    root, "test"
)

development_features = pd.concat(
    [train_features, validation_features],
    ignore_index=True
)

#Class Distributions
distribution_table = compare_class_distributions(root)
distribution, percentages = plot_class_distributions(root)

prediction_files = {
    "Logistic Regression (Core)": root / "data/processed/predictions/logistic_regression/final_test/core_test.csv",
    "Logistic Regression (Expanded)": root / "data/processed/predictions/logistic_regression/final_test/expanded_test.csv",
    "Random Forest (Core)": root / "data/processed/predictions/random_forest/final_test/core_test.csv",
    "Random Forest (Expanded)": root / "data/processed/predictions/random_forest/final_test/expanded_test.csv",
    "Random Forest Tuned (Core)": root / "data/processed/predictions/random_forest/tuned_final_test/core_test.csv",
    "Random Forest Tuned (Expanded)": root / "data/processed/predictions/random_forest/tuned_final_test/expanded_test.csv",
    "XGBoost (Core)": root / "data/processed/predictions/xgboost/final_test/core_test.csv",
    "XGBoost (Expanded)": root / "data/processed/predictions/xgboost/final_test/expanded_test.csv",
    "XGBoost Tuned (Core)": root / "data/processed/predictions/xgboost/tuned_final_test/core_test.csv",
    "XGBoost Tuned (Expanded)": root / "data/processed/predictions/xgboost/tuned_final_test/expanded_test.csv"
}

#High Severity Errors
plot_high_severity_errors(root, prediction_files)


#Missingness
development_missingness = analyze_missingness(development_features)
test_missingness = analyze_missingness(test_features)

missingness = analyze_missingness(test_features)

output_folder = root / "src" / "evaluation" / "analysis"
output_folder.mkdir(parents=True, exist_ok=True)

for name, missingness in [("Development", development_missingness), ("Test", test_missingness)]:
    missingness = missingness[
        missingness["missing_percentage"] > 0
    ].sort_values("missing_percentage", ascending=True)
    plt.figure(figsize=(11, 8))
    plt.barh(missingness["feature"], missingness["missing_percentage"])
    plt.title(f"Percentage of Missing Values - {name} Data")
    plt.xlabel("Missing Values (%)")
    plt.ylabel("Feature")
    plt.tight_layout()
    plt.savefig(output_folder / f"{name.lower()}_missingness.png", dpi=300, bbox_inches="tight")

    plt.show()
    plt.close()



#Temporal Differences
numeric_comparison = compare_numeric_features(development_features, test_features)
numeric_comparison.to_csv(output_folder / "numeric_feature_comparison.csv", index=False)

table_data = numeric_comparison.round(2)
fig, ax = plt.subplots(figsize=(12, len(table_data) * 0.5 + 1.5))
ax.axis("off")

table = ax.table(cellText=table_data.values, colLabels=table_data.columns, cellLoc="center", loc="center", bbox=[0, 0.12, 1, 0.78])
table.auto_set_font_size(False)
table.set_fontsize(9)
table.scale(1.2, 1.5)

ax.set_title("Numeric Feature Comparison: Development vs. Test", fontsize=14, pad=2)
plt.tight_layout()
plt.savefig(output_folder / "numeric_feature_comparison.png", dpi=300, bbox_inches="tight")

plt.show()
plt.close()


#Missclassifications
misclassification_results = analyze_misclassified_classes(prediction_files)
plot_misclassification_heatmaps(prediction_files, root)

