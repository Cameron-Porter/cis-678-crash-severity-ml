import pandas as pd
from pathlib import Path
root = Path(__file__).resolve().parents[2]

baseline_metrics = pd.read_csv(root / 'results' / 'baseline_handoff' / 'metrics.csv')
baseline_per_class = pd.read_csv(root / 'results' / 'baseline_handoff' / 'per_class.csv')
random_forest_metrics = pd.read_csv(root / 'results' / 'random_forest' / "tuning_results.csv")

from src.models import xgboost_model
from src.models import random_forest
from src.models import data

inputs = data.load_baseline_inputs(root)
xg_metrics, models = xgboost_model.tune_xgboost(inputs)
results = xgboost_model.evaluate_xgboost_models(inputs, models)
xgboost_model.save_xgboost_results(root, inputs, models, results)

forest_metrics, models = random_forest.tune_random_forest(inputs)
results = random_forest.evaluate_random_forest_models(inputs, models)
random_forest.save_random_forest_results(root, inputs, models, results)

