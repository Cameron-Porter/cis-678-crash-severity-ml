import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from src.models import xgboost_model
from src.models import random_forest
from src.models import logistic_regression
from src.models import majority_baseline
from src.models import tune_baselines
from src.models import data

root = Path(__file__).resolve().parents[2]

test = pd.read_csv(root / "data/processed/test.csv")

X_test = test.drop(columns=["SEVERITY"])
y_test = test["SEVERITY"]

print(test.columns.tolist())


