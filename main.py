import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import RandomizedSearchCV
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import joblib

df=pd.read_csv("electricity_bill_prediction_20000_eda_practice.csv")

# print(df.shape)
# print(df.columns)
# print(df.dtypes)
# print(df.info())
# print(df.describe())
# print(df.isnull().sum())
# print(df.duplicated().sum())

## fullfill missing value

df = df.fillna(df.mean(numeric_only=True))
df["season"] = df["season"].fillna(df["season"].mode()[0])

##-----EDA-----

# sns.heatmap(df.corr(numeric_only=True),annot=True)#show corrilation of numbric columns only traget is next bill col.
# plt.show()
# sns.boxplot(x="season",y="next_bill_amount",data=df)#
# plt.show()
# sns.histplot(df["next_bill_amount"], kde=True)

# plt.title("Next Bill Distribution")
# plt.xlabel("Next Bill")
# plt.ylabel("Count")

# plt.show()

# numeric_cols = df.select_dtypes(
#     include=np.number
# ).columns.drop("next_bill_amount", errors="ignore")

# plt.figure(figsize=(12, 6))

# plt.figure(figsize=(8, 5))

# sns.countplot(data=df, x="season")

# plt.title("Season Distribution")
# plt.show()

# plt.figure(figsize=(8, 5))

# sns.boxplot(
#     data=df,
#     x="season",
#     y="previous_bill_amount"
# )

# plt.title("Season vs Previous Bill Amount")
# plt.xlabel("Season")
# plt.ylabel("Previous Bill Amount")

# plt.show()

# numeric_cols = df.select_dtypes(include=np.number).columns

# plt.figure(figsize=(14, 7))

# sns.boxplot(data=df[numeric_cols])

# plt.title("Outlier Detection Using Boxplot")
# plt.xticks(rotation=45)
# plt.show()

# plt.figure(figsize=(8, 5))

# sns.scatterplot(
#     data=df,
#     x="previous_bill_amount",
#     y="next_bill_amount"
# )

# plt.title("Previous Bill vs Next Bill")
# plt.xlabel("Previous Bill Amount")
# plt.ylabel("Next Bill Amount")

# plt.show()
# print(df.columns)

numeric_cols = df.select_dtypes(include=np.number).columns

for col in numeric_cols:

    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)

    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    df[col] = df[col].clip(lower, upper)

# plt.figure(figsize=(14, 7))

# sns.boxplot(data=df[numeric_cols])

# plt.title("Boxplot After Outlier Handling")
# plt.xticks(rotation=45)

# plt.show()

# check_cols = [
#     "next_bill_amount",
#     "num_people",
#     "billing_days"
# ]

# for col in check_cols:
#     plt.figure(figsize=(7, 4))

#     sns.boxplot(x=df[col])

#     plt.title(f"Outlier Detection - {col}")
#     plt.show()

## -----TRAIN MODEL-----

skewed_col = [
    "ac_usage_hours"
]

other_num_col = [
    "previous_bill_amount",
    "previous_units",
    "current_units",
    "fan_usage_hours",
    "other_appliance_hours",
    "num_people",
    "billing_days"
]

normal_col = [
    "season"
]
X = df.drop("next_bill_amount", axis=1)
y = df["next_bill_amount"]


X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.30,random_state=42)

skew_pipeline = Pipeline(steps=[
    ("log_transform", FunctionTransformer(np.log1p)),
    ("scale", StandardScaler())
])

plain_num_pipeline = Pipeline(steps=[
    ("scale", StandardScaler())
])

normal_pipeline = Pipeline(steps=[
    ("encode", OneHotEncoder(handle_unknown="ignore"))
])

# print(df.skew(numeric_only=True))

Preprocessor = ColumnTransformer(transformers=[
    ("Skewed_Pipeline", skew_pipeline, skewed_col),
    ("Plain_Numeric", plain_num_pipeline, other_num_col),
    ("Normal", normal_pipeline, normal_col)
])

##-----Decision Tree Regressor {ML model } ------

rf_pipeline = Pipeline(steps=[
    ("preprocessor", Preprocessor),
    ("regressor", RandomForestRegressor(random_state=42))
])
rf_pipeline.fit(X_train, y_train)
y_pred = rf_pipeline.predict(X_test)

print("R2 Score:", r2_score(y_test, y_pred))
print("MAE:", mean_absolute_error(y_test, y_pred))
print("RMSE:", np.sqrt(mean_squared_error(y_test, y_pred)))

##----randomforest tuning--

param_grid = {
    "regressor__n_estimators": [100, 200, 300, 400, 500],
    "regressor__max_depth": [None, 5, 10, 15, 20, 30],
    "regressor__min_samples_split": [2, 5, 10],
    "regressor__min_samples_leaf": [1, 2, 4],
    "regressor__max_features": [1.0, "sqrt", "log2"]
}

random_search = RandomizedSearchCV(
    estimator=rf_pipeline,
    param_distributions=param_grid,
    n_iter=20,
    cv=5,
    scoring="neg_mean_absolute_error",
    random_state=42,
    n_jobs=-1,
    verbose=1
)

random_search.fit(X_train, y_train)
best_model = random_search.best_estimator_
y_pred = best_model.predict(X_test)

print("RR2 Score:", r2_score(y_test, y_pred))
print("RMAE:", mean_absolute_error(y_test, y_pred))
print("RRMSE:", np.sqrt(mean_squared_error(y_test, y_pred)))

joblib.dump(best_model, "electricity_model.pkl")