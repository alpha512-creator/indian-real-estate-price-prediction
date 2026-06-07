# 🏢 Indian Real Estate Price Prediction Portal

Welcome to the **Indian Real Estate Price Prediction Portal** (also referred to as the **Indian Real Estate Price Prediction Valuation** system). This is a production-grade, real-time property valuation and analytics portal powered by Machine Learning and Streamlit.

It features a customized, visually premium Streamlit dashboard with a built-in security gateway (Valuation & Analytics Hub) and interactive ML-driven predictive tools.

---

## 🌟 Key Tabs & Features

### 1. 🔒 Security Gateway (Sign In / Create Account)
* **Description**: Custom login gate preventing unauthorized access to downstream system functions.
* **Portal Header**: `"Indian Real Estate Price Prediction Portal"`
* **Portal Subheader**: `"Valuation & Analytics Hub"`
* **Tabs**: `🔒 Sign In` and `📝 Create Account`

### 2. 💡 Live Valuation Studio
* **Interactive Property Specifications**: Allows users to configure specifications dynamically in the sidebar (`Real-Time Property Valuation Engine`):
  * **Location / Area** (e.g., `"Avadi, Chennai"`)
  * **Total Built-up Sqft** (300 to 10,000 SqFt)
  * **BHK (Bedrooms)** (1 to 10 BHK)
  * **Bathrooms Count** (1 to 8 Baths)
* **🔮 Intelligent Market Valuation**: Estimates the fair market value in real-time, complete with a confidence range built using the model's MAE.
* **📋 Property Summary**: Displays location, size, bedroom configuration, bathroom count, and estimated Price/SqFt.
* **📈 Local Feature Sensitivity Analysis (What-If Advisor)**: Shows the direct impact of:
  * Expanding Size (+200 SqFt)
  * Adding 1 BHK (Bedroom)
  * Adding 1 Bathroom

### 3. 🏠 Market Comparables Explorer
* **🏠 Nearby Market Comparables Finder**: Pulls active property data for the selected location to show:
  * **Local Area Average Price**
  * **Local Area Median Price**
  * **Valuation Deviation From Median** (%)
  * **Comparables Table**: Lists matching project name, price, area, BHK, and bathroom specs.

### 4. 📊 Market Analytics Hub
* **📊 Exploratory Real Estate Data Analytics**: Displays price distribution graphs annotated with the user's current live estimation.
* **Feature Correlation**: Displays a correlation matrix heatmap for numeric attributes (`total_sqft`, `bath`, `bhk`, `price`).
* **🔮 Predictive Insights & Feature Importance**: Displays the relative predictive influence of features within the trained XGBoost model.
* **🎯 AI Decision Analysis**: Breakdowns structural findings (Location Dominance, Size is Key, Bedrooms vs Bathrooms collinearity).

---

## 📂 Project Structure

```
RealState/
├── data/
│   ├── cleaned_visualization_data.csv   # Preprocessed visualization and training dataset
│   └── users.db                         # Local SQLite database (Generated automatically on first launch)
├── models/
│   ├── indian_house_pipeline.joblib     # Serialized ML Preprocessing & XGBoost Pipeline
│   └── test_data_indian.joblib          # Evaluated test split features and target variables
├── app.py                               # Premium Streamlit Dashboard application (Indian Real Estate Price Prediction Valuation)
├── auth.py                              # Security layer (Database initialization, login/registration UI)
├── train.ipynb                          # Production ML training and serialization notebook
├── model.ipynb                          # Research notebook containing EDA & modeling details
├── requirements.txt                     # System Python dependencies
└── README.md                            # Documentation
```

---

## ⚡ Setup & Installation

### 1. Install Dependencies
Ensure you have Python 3.8+ installed. Run the following command in your terminal to install the necessary packages:
```bash
pip install -r requirements.txt
```

### 2. Launch the Application
Launch the customized, glassmorphism-styled web portal by running:
```bash
streamlit run app.py
```
This will start the local server and open the portal in your default browser (usually at `http://localhost:8501`).
---

## 🔒 Authentication & Credentials

When you launch the portal for the first time, a database (`data/users.db`) is automatically initialized and seeded with the following default administrator credentials:

* **Username**: `admin`
* **Password**: `admin`

You can use the **Create Account** tab on the login screen to register new user accounts securely in your local environment.

---

## 🛠️ ML Pipeline Details

The underlying Machine Learning model employs a robust transformation and regression architecture:
- **Numerical Pipeline**: Median imputation and standard scaling on feature inputs (`total_sqft`, `bath`, `bhk`).
- **Categorical Pipeline**: Constant missing value imputation and one-hot encoding on `location`.
- **Target Transformation**: The `XGBRegressor` core model (trained with `n_estimators=100`, `max_depth=5`, `learning_rate=0.1`) is wrapped in a `TransformedTargetRegressor` utilizing a logarithmic transformation (`np.log1p`/`np.expm1`) to manage right-skewed property valuation distributions.
- **Evaluation**: The model training and evaluation metrics are documented in [train.ipynb](file:///d:/ML_engg/RealState/train.ipynb).

