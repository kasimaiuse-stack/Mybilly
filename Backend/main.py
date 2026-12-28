import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
import joblib
from Backend.database import register_user,login_user,save_electricity_record,get_electricity_history,get_dashboard_data 
from fastapi.middleware.cors import CORSMiddleware
   

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load ML Model
model = joblib.load("electricity_model.pkl")


# Registration Data
class RegisterData(BaseModel):
    name: str
    email: str
    password: str


# Login Data
class LoginData(BaseModel):
    email: str
    password: str

#validation karta he particular col. ka datatype float ,int,str etc hona chahiye
# Prediction Data
class PredictionData(BaseModel):
    user_id: int
    previous_bill_amount: float
    previous_units: float
    current_units: float
    ac_usage_hours: float
    fan_usage_hours: float
    other_appliance_hours: float
    num_people: int
    billing_days: int
    season: str


# Home API
@app.get("/")
def home():

    return {
        "message": "Electricity Bill Prediction API is Running!"
    }


# Registration API
@app.post("/register")
def register(data: RegisterData):

    result = register_user(
        data.name,
        data.email,
        data.password
    )

    if result == False:
        return {
            "message": "Email Already Registered!"
        }

    return {
        "message": "User Registered Successfully!",
        "name": data.name,
        "email": data.email
    }


# Login API
@app.post("/login")
def login(data: LoginData):

    result = login_user(
        data.email,
        data.password
    )

    if result is None:
        return {
            "message": "User Not Found!"
        }

    if result == False:
        return {
            "message": "Incorrect Password!"
        }

    return {
        "message": "Login Successful!",
        "user_id": result
    }


# ML Electricity Bill Prediction API
@app.post("/predict")
def predict(data: PredictionData):
# User se previous_bill_amount ki value lekar
# DataFrame ke previous_bill_amount column mein store kar rahe hain.
# Ye DataFrame baad mein ML model ko prediction ke liye diya jayega.
    # User Input Data
    input_data = pd.DataFrame([{
        "previous_bill_amount": data.previous_bill_amount,
        "previous_units": data.previous_units,
        "current_units": data.current_units,
        "ac_usage_hours": data.ac_usage_hours,
        "fan_usage_hours": data.fan_usage_hours,
        "other_appliance_hours": data.other_appliance_hours,
        "num_people": data.num_people,
        "billing_days": data.billing_days,
        "season": data.season
    }])

    # Predict Next Electricity Bill
    prediction = model.predict(input_data)

    # Save Prediction Record in Database
    save_electricity_record(
        data.user_id,
        data.previous_bill_amount,
        data.previous_units,
        data.current_units,
        data.ac_usage_hours,
        data.fan_usage_hours,
        data.other_appliance_hours,
        data.num_people,
        data.billing_days,
        data.season,
        float(prediction[0])
    )

    # Return Prediction
    return {
        "message": "Prediction Saved Successfully!",
        "predicted_next_bill": round(float(prediction[0]), 2)
    }
# user bill history API

@app.get("/history/{user_id}")
def history(user_id: int):

    records = get_electricity_history(user_id)

    return {
        "user_id": user_id,
        "total_records": len(records),
        "history": records
    }

#user ka total and latest pridiction deshboard par dikhaya
@app.get("/dashboard/{user_id}")
def dashboard(user_id: int):

    result = get_dashboard_data(user_id)

    return {
        "user_id": user_id,
        "total_predictions": result["total_predictions"],
        "latest_predicted_bill": result["latest_predicted_bill"]
    }

