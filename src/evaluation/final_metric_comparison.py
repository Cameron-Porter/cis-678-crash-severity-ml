import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[2]
file_path1 = root / 'src' / 'evaluation' / 'all_metrics_test_models.png'

#Grabs all metrics
logistic_metrics = pd.read_csv(root / 'results' / 'logistic_regression' / 'final_test' / 'metrics.csv')
baselines_tuned = pd.read_csv(root / 'results' / 'baseline_tuning' / 'final_test' / 'comparison.csv')
logistic_tuned = baselines_tuned.tail(2)
majority_tuned = baselines_tuned.head(2)
logistic_metrics.insert(0, 'model_name', ['logistic_core', 'logistic_expanded'])
logistic_tuned.insert(0, 'model_name', ['tuned_logistic_core', 'tuned_logistic_expanded'])
majority_tuned.insert(0, 'model_name', ['tuned_majority_core', 'tuned_majority_expanded'])
baselines = pd.concat([majority_tuned, logistic_metrics, logistic_tuned], ignore_index = True)

random_forest_metrics = pd.read_csv(root / 'results' / 'random_forest' / 'final_test' / 'metrics.csv')
forest_tuning = pd.read_csv(root / 'results' / 'random_forest' / 'tuned_final_test' / 'metrics.csv')
random_forests = pd.concat([random_forest_metrics, forest_tuning], ignore_index = True)
random_forests.insert(0, 'model_name', ['random_forest_core', 'random_forest_expanded', 'tuned_random_forest_core', 'tuned_random_forest_expanded'])

#forest_per_class = pd.read_csv(root / 'results' / 'random_forest' / 'per_class.csv')

xgboost_metrics = pd.read_csv(root / 'results' / 'xgboost' / 'final_test' / 'metrics.csv')
xgboost_tuning = pd.read_csv(root / 'results' / 'xgboost' / 'tuned_final_test' / 'metrics.csv')
xgboosts = pd.concat([xgboost_metrics, xgboost_tuning], ignore_index = True)
xgboosts.insert(0, 'model_name', ['xgboost_core', 'xgboost_expanded', 'tuned_xgboost_core', 'tuned_xgboost_expanded'])

#xgboost_per_class = pd.read_csv(root / 'results' / 'xgboost' / 'per_class.csv')

#Modifies metric tables
#forest_tuning = forest_tuning.iloc[[0,7]]
#forest_tuning.iloc[[0, 1]] = forest_tuning.iloc[[1, 0]].values
#random_forest_metrics = pd.concat([random_forest_metrics, forest_tuning], ignore_index=True)
#random_forest_metrics.insert(0, 'model_id', ['random_forest_core', 'random_forest_expanded', 'tuned_rf_core', 'tuned_rf_expanded'])

#xgboost_tuning = xgboost_tuning.iloc[[0,7]]
#xgboost_tuning.iloc[[0, 1]] = xgboost_tuning.iloc[[1, 0]].values
#xgboost_metrics = pd.concat([xgboost_metrics, xgboost_tuning], ignore_index=True)
#xgboost_metrics.insert(0, 'model_id', ['xgboost_core', 'xgboost_expanded', 'tuned_xgboost_core', 'tuned_xgboost_expanded'])

#Combines all metric tables into one
all_metrics = pd.concat([baselines, random_forests, xgboosts], ignore_index=True)
all_metrics[['accuracy','high_severity_recall', 'macro_f1']] = all_metrics[['accuracy','high_severity_recall', 'macro_f1']].round(4)
all_metrics.drop(columns=['configuration', 'train_rows', 'test_rows', 'model_id', 'n_estimators', 'max_depth', 'min_samples_leaf', 'min_samples_leaf', 
                          'max_features', 'min_samples_split', 'class_weight', 'predicted_class', 'iterations', 'C', 'learning_rate', 'subsample', 
                          'colsample_bytree', 'min_child_weight'], inplace=True)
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