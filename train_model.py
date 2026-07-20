import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

df = pd.read_csv("dataset/housing.csv")

encoder = LabelEncoder()

df["City"] = encoder.fit_transform(df["City"])

X = df.drop("Price", axis=1)
y = df["Price"]

model = RandomForestRegressor(
    n_estimators=300,
    random_state=42
)

model.fit(X, y)

joblib.dump(model, "models/house_price_model.pkl")
joblib.dump(encoder, "models/city_encoder.pkl")

print("Training Complete")