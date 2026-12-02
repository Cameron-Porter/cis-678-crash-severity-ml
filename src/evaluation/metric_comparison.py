import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[2]
file_path1 = root / 'src' / 'evaluation' / 'all_metrics_table.png'

#Grabs all metrics
baseline_metrics = pd.read_csv(root / 'results' / 'baseline_handoff' / 'metrics.csv')
baseline_per_class = pd.read_csv(root / 'results' / 'baseline_handoff' / 'per_class.csv')
random_forest_metrics = pd.read_csv(root / 'results' / 'random_forest' / 'metrics.csv')
xgboost_metrics = pd.read_csv(root / 'results' / 'xgboost' / 'metrics.csv')

#Modifies metric tables to match
random_forest_metrics.insert(0, 'model_id', ['random_forest_core', 'random_forest_expanded'])
xgboost_metrics.insert(0, 'model_id', ['xgboost_core', 'xgboost_expanded'])
random_forest_metrics.drop(columns=['configuration', 'train_rows', 'n_estimators'], inplace=True)
xgboost_metrics.drop(columns=['configuration', 'train_rows', 'n_estimators'], inplace=True)

#Combines all metric tables into one
all_metrics = pd.concat([baseline_metrics, random_forest_metrics, xgboost_metrics], ignore_index=True)
all_metrics[['accuracy','high_severity_recall', 'macro_f1']] = all_metrics[['accuracy','high_severity_recall', 'macro_f1']].round(4)

percentage_columns = ["accuracy", "macro_f1", "high_severity_recall"]

for col in percentage_columns:
    all_metrics[col] = all_metrics[col].map(lambda x: f"{x * 100:.2f}%")

#Creates table png of all metrics
fig, ax = plt.subplots(figsize=(7, 3))
ax.axis('off')
all_metrics_table = ax.table(cellText=all_metrics.values, colLabels=all_metrics.columns, loc='center', cellLoc='center')
all_metrics_table.auto_set_font_size(False)
all_metrics_table.set_fontsize(10)
all_metrics_table.scale(1.2, 1.5)
all_metrics_table.auto_set_column_width(col=list(range(len(all_metrics.columns))))

plt.tight_layout()
plt.savefig(file_path1, bbox_inches="tight", dpi=300)
plt.close()

print(all_metrics)
