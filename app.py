import sqlite3
import joblib
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="House Price Predictor", page_icon="🏠", layout="wide")

# ---------- Load ----------
model = joblib.load("models/house_price_model.pkl")
encoder = joblib.load("models/city_encoder.pkl")

# ---------- Helpers ----------
def calculate_emi(principal, annual_rate, years):
    r = annual_rate / (12 * 100)
    n = years * 12
    if r == 0:
        return principal / n
    return (principal * r * (1 + r) ** n) / ((1 + r) ** n - 1)

conn = sqlite3.connect("housing.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS predictions(
id INTEGER PRIMARY KEY AUTOINCREMENT,
city TEXT,
area INTEGER,
bedrooms INTEGER,
bathrooms INTEGER,
age INTEGER,
parking INTEGER,
furnished INTEGER,
predicted_price REAL,
prediction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

st.title("🏠 Smart House Price Predictor")

cities = list(encoder.classes_)

city = st.selectbox("City", cities)
area = st.number_input("Area (sq.ft)", 500, 10000, 1200)
bedrooms = st.slider("Bedrooms",1,8,3)
bathrooms = st.slider("Bathrooms",1,8,2)
age = st.slider("House Age",0,50,5)
parking = st.slider("Parking",0,5,1)
furnished = st.selectbox("Furnished",["No","Yes"])

price = None

if st.button("Predict Price"):
    furnished_value = 1 if furnished=="Yes" else 0
    city_value = encoder.transform([city])[0]
    price = model.predict([[city_value,area,bedrooms,bathrooms,age,parking,furnished_value]])[0]

    conn.execute(
        """INSERT INTO predictions(city,area,bedrooms,bathrooms,age,parking,furnished,predicted_price)
           VALUES(?,?,?,?,?,?,?,?)""",
        (city,area,bedrooms,bathrooms,age,parking,furnished_value,float(price))
    )
    conn.commit()

    st.success(f"Estimated Price: ₹{price:,.0f}")

    loan = st.slider("Loan Amount (₹)",100000,int(price),int(price*0.8),50000)
    rate = st.slider("Interest Rate (%)",6.0,12.0,8.5)
    years = st.slider("Loan Duration (Years)",5,30,20)
    emi = calculate_emi(loan,rate,years)
    st.metric("Monthly EMI",f"₹{emi:,.0f}")

    score = 50
    if age<=5: score+=20
    if parking>=2: score+=10
    if furnished_value: score+=10
    if area>=1500: score+=10
    score=min(score,100)

    c1,c2=st.columns(2)
    c1.metric("Estimated Price",f"₹{price:,.0f}")
    c2.metric("Investment Score",f"{score}/100")

    gauge=go.Figure(go.Indicator(mode="gauge+number",value=score,
        title={"text":"Investment Rating"},
        gauge={"axis":{"range":[0,100]}}))
    st.plotly_chart(gauge,use_container_width=True)

    df=pd.read_csv("dataset/housing.csv")
    st.plotly_chart(px.histogram(df,x="Price",title="Price Distribution"),use_container_width=True)
    st.plotly_chart(px.bar(df.groupby("City")["Price"].mean().reset_index(),
                           x="City",y="Price",title="Average Price by City"),
                    use_container_width=True)
    st.plotly_chart(px.scatter(df,x="Area",y="Price",color="City",size="Bedrooms",
                               title="Area vs Price"),use_container_width=True)

    st.subheader("Similar Properties")
    st.dataframe(df[(df["City"]==city)&(abs(df["Area"]-area)<=300)])

st.subheader("Prediction History")
history=pd.read_sql("SELECT * FROM predictions ORDER BY id DESC",conn)
st.dataframe(history,use_container_width=True)
conn.close()
