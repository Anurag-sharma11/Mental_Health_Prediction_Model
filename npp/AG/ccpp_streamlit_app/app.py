import warnings
warnings.filterwarnings('ignore')

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsRegressor
from sklearn.metrics import r2_score

# ---------------------------
# Streamlit App Title
# ---------------------------
st.title("Combined Cycle Power Plant Prediction App ⚡")
st.markdown("Predict the **Energy Output (PE)** using Machine Learning Models.")

# ---------------------------
# Load Data
# ---------------------------
data = pd.read_excel("Folds5x2_pp.xlsx")
st.subheader("📊 Dataset Preview")
st.dataframe(data.head())

# ---------------------------
# Data Insights
# ---------------------------
if st.checkbox("Show Data Info & Description"):
    st.write(data.describe())
    st.write("Shape:", data.shape)
    st.write("Missing Values:", data.isnull().sum().sum())

# ---------------------------
# Correlation Heatmap
# ---------------------------
if st.checkbox("Show Correlation Heatmap"):
    fig, ax = plt.subplots()
    sns.heatmap(data.corr(), annot=True, cmap='coolwarm', ax=ax)
    st.pyplot(fig)

# ---------------------------
# Train Models
# ---------------------------
X = data.iloc[:, 0:4]
Y = data.iloc[:, 4:5]

X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.10, random_state=42)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

models = {
    "Linear Regression": LinearRegression(),
    "Decision Tree": DecisionTreeRegressor(),
    "Random Forest": RandomForestRegressor(),
    "Support Vector Regressor": SVR(kernel='linear'),
    "KNN Regressor": KNeighborsRegressor(n_neighbors=3)
}

scores = {}

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    scores[name] = r2_score(y_test, y_pred)

# ---------------------------
# Show Model Performance
# ---------------------------
st.subheader("📈 Model Accuracy (R² Score)")
score_df = pd.DataFrame(list(scores.items()), columns=["Model", "R2 Score"])
st.dataframe(score_df)

# ---------------------------
# Prediction Inputs
# ---------------------------
st.subheader("🔮 Try Your Own Prediction")
AT = st.number_input("Atmospheric Temperature (°C)", 0.0, 50.0, 14.96)
V = st.number_input("Exhaust Vacuum (cm Hg)", 20.0, 90.0, 41.76)
AP = st.number_input("Ambient Pressure (mbar)", 900.0, 1100.0, 1024.07)
RH = st.number_input("Relative Humidity (%)", 0.0, 100.0, 73.17)

input_data = np.array([[AT, V, AP, RH]])
scaled_input = scaler.transform(input_data)

# ---------------------------
# Select Model for Prediction
# ---------------------------
selected_model_name = st.selectbox("Select Model", list(models.keys()))
selected_model = models[selected_model_name]
predicted_output = selected_model.predict(scaled_input)[0]

st.success(f"Predicted Energy Output (PE): **{predicted_output:.2f} MW** using {selected_model_name}")

# ---------------------------
# Show Comparison Chart
# ---------------------------
if st.checkbox("Show Actual vs Predicted (Random Forest Example)"):
    y_pred_rf = models["Random Forest"].predict(X_test)
    fig, ax = plt.subplots()
    ax.scatter(y_test, y_pred_rf, color='blue', alpha=0.6)
    ax.set_xlabel("Actual PE")
    ax.set_ylabel("Predicted PE")
    ax.set_title("Actual vs Predicted (Random Forest)")
    st.pyplot(fig)
