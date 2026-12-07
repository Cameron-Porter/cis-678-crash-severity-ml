import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[2]
file_path1 = root / 'src' / 'evaluation' / 'all_metrics_validation.png'

#Grabs all metrics
baseline_metrics = pd.read_csv(root / 'results' / 'baseline_handoff' / 'metrics.csv')
baseline_per_class = pd.read_csv(root / 'results' / 'baseline_handoff' / 'per_class.csv')
logistic_tuned = pd.read_csv(root / 'results' / 'baseline_tuning' / 'comparison.csv')
logistic_tuned = logistic_tuned.tail(2)
logistic_tuned.insert(0, 'model_id', ['tuned_logistic_core', 'tuned_logistic_expanded'])
baselines = pd.concat([baseline_metrics, logistic_tuned], ignore_index = True)

random_forest_metrics = pd.read_csv(root / 'results' / 'random_forest' / 'metrics.csv')
forest_tuning = pd.read_csv(root / 'results' / 'random_forest' / 'tuning_results.csv')
forest_per_class = pd.read_csv(root / 'results' / 'random_forest' / 'per_class.csv')

xgboost_metrics = pd.read_csv(root / 'results' / 'xgboost' / 'metrics.csv')
xgboost_tuning = pd.read_csv(root / 'results' / 'xgboost' / 'tuning_results.csv')
xgboost_per_class = pd.read_csv(root / 'results' / 'xgboost' / 'per_class.csv')

#Modifies metric tables
forest_tuning = forest_tuning.iloc[[0,7]]
forest_tuning.iloc[[0, 1]] = forest_tuning.iloc[[1, 0]].values
random_forest_metrics = pd.concat([random_forest_metrics, forest_tuning], ignore_index=True)
random_forest_metrics.insert(0, 'model_id', ['random_forest_core', 'random_forest_expanded', 'tuned_rf_core', 'tuned_rf_expanded'])

xgboost_tuning = xgboost_tuning.iloc[[0,7]]
xgboost_tuning.iloc[[0, 1]] = xgboost_tuning.iloc[[1, 0]].values
xgboost_metrics = pd.concat([xgboost_metrics, xgboost_tuning], ignore_index=True)
xgboost_metrics.insert(0, 'model_id', ['xgboost_core', 'xgboost_expanded', 'tuned_xgboost_core', 'tuned_xgboost_expanded'])

#Combines all metric tables into one
all_metrics = pd.concat([baselines, random_forest_metrics, xgboost_metrics], ignore_index=True)
all_metrics[['accuracy','high_severity_recall', 'macro_f1']] = all_metrics[['accuracy','high_severity_recall', 'macro_f1']].round(4)
all_metrics.drop(columns=['configuration', 'train_rows', 'n_estimators', 'feature_set', 'max_depth', 'learning_rate', 'subsample', 'min_samples_leaf', 'class_weight', 'validation_rows', 'predicted_class', 'model', 'iterations', 'C', 'learning_rate', 'subsample'], inplace=True)
all_metrics = all_metrics.sort_values(by="macro_f1", ascending=False)

#Converts decimals into percentages
percentage_columns = ["accuracy", "macro_f1", "high_severity_recall"]

for col in percentage_columns:
    all_metrics[col] = all_metrics[col].map(lambda x: f"{x * 100:.2f}%")

#Creates table png of all metrics
fig, ax = plt.subplots(figsize=(7, 4))
ax.axis('off')
all_metrics_table = ax.table(cellText=all_metrics.values, colLabels=all_metrics.columns, loc='center', cellLoc='center')
all_metrics_table.auto_set_font_size(False)
all_metrics_table.set_fontsize(10)
all_metrics_table.scale(1.2, 1.5)
all_metrics_table.auto_set_column_width(col=list(range(len(all_metrics.columns))))


plt.tight_layout()
plt.savefig(file_path1, bbox_inches="tight", dpi=300)
plt.close()