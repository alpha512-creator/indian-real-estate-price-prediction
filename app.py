import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from joblib import load

# 1. IMPORT THE SECURITY MANAGER LAYER
from auth import init_auth_session, render_login_page

st.set_page_config(
    page_title="Indian Real Estate Price Prediction", 
    page_icon="📊", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# 2. RUN SCRIPT ACCESS CHECK CONTROL
init_auth_session()

if not st.session_state["authenticated"]:
    render_login_page()
    st.stop()  # HALTS ALL DOWNSTREAM CODE EXECUTION COMPLETELY UNTIL AUTHENTICATED

# Set sleek color typography maps for graphs
sns.set_theme(style="dark", palette="muted")
plt.rcParams.update({
    'figure.facecolor': '#111216',
    'axes.facecolor': '#1e2029',
    'text.color': '#e0e0e0',
    'axes.labelcolor': '#e0e0e0',
    'xtick.color': '#a0a0a0',
    'ytick.color': '#a0a0a0',
    'grid.color': '#2a2d3d',
    'font.family': 'sans-serif'
})

# --- Inject CSS for Premium Glassmorphism Look ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    .stApp {
        background-color: #0b0c10;
        color: #e0e0e0;
    }
    
    section[data-testid="stSidebar"] {
        background-color: #111216;
        border-right: 1px solid #1f232d;
    }
    
    .glass-card {
        background: rgba(30, 32, 41, 0.6);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
    }
    
    .glow-header {
        background: linear-gradient(135deg, #6c5ce7 0%, #a8a5e6 50%, #00cec9 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 5px;
        text-shadow: 0 0 30px rgba(108, 92, 231, 0.3);
    }
    
    div[data-testid="stMetricValue"] {
        font-family: 'Outfit', sans-serif;
        font-size: 2.2rem !important;
        font-weight: 800;
        color: #00cec9 !important;
        text-shadow: 0 0 10px rgba(0, 206, 201, 0.2);
    }
    
    div[data-testid="stMetricLabel"] {
        font-size: 0.95rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #a0a0a0 !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: transparent;
    }
 
    .stTabs [data-baseweb="tab"] {
        background-color: #111216;
        border: 1px solid #1f232d;
        border-radius: 8px;
        padding: 10px 20px;
        color: #a0a0a0;
        font-weight: 600;
        transition: all 0.3s ease;
    }
 
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #6c5ce7 0%, #4834d4 100%);
        color: #ffffff !important;
        border: none;
        box-shadow: 0 4px 15px rgba(108, 92, 231, 0.4);
    }
</style>
""", unsafe_allow_html=True)

def format_indian_currency(val):
    if val >= 100:
        return f"₹{val/100:.2f} Cr"
    else:
        return f"₹{val:.2f} Lakhs"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load Assets Safely
@st.cache_resource
def load_assets():
    pipeline = load(os.path.join(BASE_DIR, 'models', 'indian_house_pipeline.joblib'))
    X_test, y_test = load(os.path.join(BASE_DIR, 'models', 'test_data_indian.joblib'))
    raw_data = pd.read_csv(os.path.join(BASE_DIR, 'data', 'cleaned_visualization_data.csv'))
    return pipeline, X_test, y_test, raw_data

try:
    pipeline, X_test, y_test, raw_data = load_assets()
    
    # Robust Transformer Key Lookup Protection Strategy
    preprocessor = pipeline.named_steps['preprocessor']
    cat_pipeline = preprocessor.named_transformers_['cat']
    locations_list = sorted(cat_pipeline.named_steps['onehot'].categories_[0])
except Exception as e:
    st.error(f"⚠️ Error loading model assets. Error: {e}")
    st.stop()

# --- Sidebar Inputs ---
st.sidebar.markdown(f"""
<div style="text-align: center; padding: 15px 0;">
    <h3 style="margin: 0; color: #6c5ce7; font-weight:800;">🏢 Real-Time Property Valuation Engine</h3>
    <p style="font-size: 0.85rem; color: #2ecc71; margin-top: 5px;">● User: {st.session_state['username']}</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.header("🔧 Property Specifications")
location = st.sidebar.selectbox("Location / Area", locations_list, index=locations_list.index("Avadi, Chennai") if "Avadi, Chennai" in locations_list else 0)
sqft = st.sidebar.slider("Total Built-up Sqft", 300, 10000, 1500, step=50)
bhk = st.sidebar.slider("BHK (Bedrooms)", 1, 10, 3)
bath = st.sidebar.slider("Bathrooms Count", 1, 8, 3)

st.sidebar.markdown("---")
if st.sidebar.button("🚪 Terminate Session & Logout", width="stretch"):
    st.session_state["authenticated"] = False
    st.session_state["username"] = None
    st.rerun()

# --- Header Banner ---
st.markdown('<div class="glow-header">Indian Real Estate Price Prediction Valuation</div>', unsafe_allow_html=True)
st.markdown("<p style='color:#a0a0a0; font-size:1.1rem; margin-bottom: 25px;'>Real-time valuation engines, market comparables, and analytics dashboards.</p>", unsafe_allow_html=True)

tabs = st.tabs([
    "💡 Live Valuation Studio", 
    "🏠 Market Comparables Explorer", 
    "📊 Market Analytics Hub"
])

# --- TAB 1: LIVE VALUATION STUDIO ---
with tabs[0]:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    col_v1, col_v2 = st.columns([2, 1])
    
    with col_v1:
        st.subheader("🔮 Intelligent Market Valuation")
        
        # Build evaluation row matching training signature exactly
        user_input = pd.DataFrame(
            [[sqft, bath, bhk, location]], 
            columns=['total_sqft', 'bath', 'bhk', 'location']
        )
        
        prediction = pipeline.predict(user_input)[0]
        
        mae_val = 57.28
        lower_bound = max(5.0, prediction - mae_val)
        upper_bound = prediction + mae_val
        
        pred_formatted = format_indian_currency(prediction)
        range_formatted = f"{format_indian_currency(lower_bound)} - {format_indian_currency(upper_bound)}"
        
        st.metric(label="Estimated Fair Market Value", value=pred_formatted, help="Calculated using optimized XGBoost transformation nodes.")
        st.markdown(f"**Confidence Valuation Range (based on MAE):** <span style='color:#00cec9; font-size:1.1rem; font-weight:700;'>{range_formatted}</span>", unsafe_allow_html=True)
        
    with col_v2:
        st.subheader("📋 Property Summary")
        st.markdown(f"""
        - **Location:** `{location}`
        - **Total Area:** `{sqft:,} Sq.Ft.`
        - **Bedrooms (BHK):** `{bhk} BHK`
        - **Bathrooms:** `{bath} Baths`
        - **Est. Price/SqFt:** `₹{(prediction*100000)/sqft:.2f}/Sq.Ft.`
        """)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📈 Local Feature Sensitivity Analysis (What-If Advisor)")
    
    current_pred = prediction
    
    # 1. Size Variation Vector
    input_sqft_plus = user_input.copy()
    input_sqft_plus['total_sqft'] = sqft + 200
    pred_sqft_plus = pipeline.predict(input_sqft_plus)[0]
    sqft_impact = pred_sqft_plus - current_pred
    
    # 2. BHK Variation Vector
    input_bhk_plus = user_input.copy()
    input_bhk_plus['bhk'] = bhk + 1
    pred_bhk_plus = pipeline.predict(input_bhk_plus)[0]
    bhk_impact = pred_bhk_plus - current_pred
    
    # 3. Bathroom Variation Vector
    input_bath_plus = user_input.copy()
    input_bath_plus['bath'] = bath + 1
    pred_bath_plus = pipeline.predict(input_bath_plus)[0]
    bath_impact = pred_bath_plus - current_pred
    
    col_s1, col_s2, col_s3 = st.columns(3)
    
    def format_impact(impact):
        return f"+₹{impact:.2f} Lakhs" if impact >= 0 else f"-₹{abs(impact):.2f} Lakhs"
            
    col_s1.metric(label="Expanding Size (+200 SqFt)", value=format_impact(sqft_impact), delta=f"{(sqft_impact/current_pred)*100:.1f}% shift")
    col_s2.metric(label="Adding 1 BHK (Bedroom)", value=format_impact(bhk_impact), delta=f"{(bhk_impact/current_pred)*100:.1f}% shift")
    col_s3.metric(label="Adding 1 Bathroom", value=format_impact(bath_impact), delta=f"{(bath_impact/current_pred)*100:.1f}% shift")
    
    fig_sens, ax_sens = plt.subplots(figsize=(8, 2.5))
    impact_vals = [sqft_impact, bhk_impact, bath_impact]
    impact_lbls = ['Add 200 SqFt', 'Add 1 BHK', 'Add 1 Bathroom']
    colors_sens = ['#2ecc71' if x >= 0 else '#e74c3c' for x in impact_vals]
    
    sns.barplot(x=impact_vals, y=impact_lbls, ax=ax_sens, hue=impact_lbls, palette=colors_sens if any(x < 0 for x in impact_vals) else 'Purples_r', legend=False)
    ax_sens.axvline(x=0, color='#e0e0e0', linestyle='--', alpha=0.5)
    ax_sens.set_xlabel("Value Shift Impact (in Lakhs)")
    st.pyplot(fig_sens)
    st.markdown('</div>', unsafe_allow_html=True)

# --- TAB 2: MARKET COMPARABLES EXPLORER ---
with tabs[1]:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("🏠 Nearby Market Comparables Finder")
    
    local_data = raw_data[raw_data['location'] == location]
    if len(local_data) == 0:
        short_loc = location.split(',')[0].strip()
        local_data = raw_data[raw_data['location'].str.contains(short_loc, case=False, na=False)]
        
    if len(local_data) > 0:
        local_avg_price = local_data['price'].mean()
        local_median_price = local_data['price'].median()
        
        price_diff = prediction - local_median_price
        price_diff_pct = (price_diff / local_median_price) * 100
        
        col_c1, col_c2, col_c3 = st.columns(3)
        col_c1.metric("Local Area Average Price", format_indian_currency(local_avg_price))
        col_c2.metric("Local Area Median Price", format_indian_currency(local_median_price))
        col_c3.metric("Valuation Deviation From Median", f"{price_diff_pct:+.1f}%")
            
        st.markdown("---")
        comparables = local_data[['Name', 'price', 'total_sqft', 'bhk', 'bath']].copy()
        comparables.columns = ['Project / Name', 'Price (Lakhs)', 'Area (SqFt)', 'BHK', 'Baths']
        st.dataframe(comparables.head(15), width="stretch")
    else:
        st.warning("No localized matching vector features found.")
    st.markdown('</div>', unsafe_allow_html=True)

# --- TAB 3: MARKET ANALYTICS HUB ---
with tabs[2]:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📊 Exploratory Real Estate Data Analytics")
    col_a1, col_a2 = st.columns(2)
    
    with col_a1:
        fig_dist, ax_dist = plt.subplots(figsize=(6, 4))
        sns.histplot(raw_data[raw_data['price'] < 1000]['price'], kde=True, ax=ax_dist, color='#6c5ce7', bins=30)
        ax_dist.set_xlabel("Price (in Lakhs)")
        
        # Add current evaluation value in the label and plot
        formatted_val = format_indian_currency(prediction)
        ax_dist.axvline(x=prediction, color='#00cec9', linestyle='--', linewidth=2, label=f'Current Evaluation: {formatted_val}')
        
        # Sleek arrow annotation to display value clearly on the graph
        ax_dist.annotate(
            formatted_val,
            xy=(prediction, ax_dist.get_ylim()[1] * 0.7),
            xytext=(prediction + 50, ax_dist.get_ylim()[1] * 0.75),
            arrowprops=dict(facecolor='#00cec9', shrink=0.08, width=1.5, headwidth=6, headlength=6),
            color='#00cec9',
            fontweight='bold',
            fontsize=9
        )
        
        ax_dist.legend()
        st.pyplot(fig_dist)

    with col_a2:
        fig_corr, ax_corr = plt.subplots(figsize=(6, 4))
        corr_matrix = raw_data[['total_sqft', 'bath', 'bhk', 'price']].corr()
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", ax=ax_corr)
        st.pyplot(fig_corr)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # --- PREDICTIVE INSIGHTS & FEATURE IMPORTANCE CARD ---
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("🔮 Predictive Insights & Feature Importance")
    st.markdown("<p style='color:#a0a0a0; font-size:0.95rem; margin-bottom: 20px;'>This chart shows exactly which property features affect the price predictions in our trained XGBoost Machine Learning model.</p>", unsafe_allow_html=True)
    
    col_i1, col_i2 = st.columns([5, 3])
    with col_i1:
        try:
            xgb_model = pipeline.named_steps['regressor'].regressor_
            importances = xgb_model.feature_importances_
            
            sqft_imp = importances[0]
            bath_imp = importances[1]
            bhk_imp = importances[2]
            loc_imp = np.sum(importances[3:])
            
            importance_df = pd.DataFrame({
                'Feature': ['Size (SqFt)', 'Bedrooms (BHK)', 'Bathrooms', 'Location (Neighborhoods)'],
                'Importance': [sqft_imp, bhk_imp, bath_imp, loc_imp]
            }).sort_values(by='Importance', ascending=False)
            
            fig_imp, ax_imp = plt.subplots(figsize=(7, 3.5))
            sns.barplot(
                x='Importance', 
                y='Feature', 
                data=importance_df, 
                ax=ax_imp, 
                palette='Purples_r',
                hue='Feature',
                legend=False
            )
            ax_imp.set_xlabel("Relative Predictive Influence (Feature Importance)")
            ax_imp.set_ylabel("")
            
            for i, (index, row) in enumerate(importance_df.iterrows()):
                ax_imp.text(
                    row['Importance'] + 0.01, 
                    i, 
                    f"{row['Importance']*100:.1f}%", 
                    va='center', 
                    color='#e0e0e0', 
                    fontweight='bold',
                    fontsize=9
                )
            st.pyplot(fig_imp)
        except Exception as e:
            st.error(f"Could not calculate feature importances: {e}")
            
    with col_i2:
        st.markdown("#### 🎯 AI Decision Analysis")
        st.markdown("""
        * **Location Dominance**: Neighborhood value and micro-market rates dictate a huge portion of property valuation. 
        * **Size is Key**: Square footage is the single strongest structural asset predictor for residential listings.
        * **Bedrooms vs Bathrooms**: Bedrooms have a distinct impact on buyer utility, whereas additional bathrooms show negligible direct weight in the model due to collinearity with size.
        """)
    st.markdown('</div>', unsafe_allow_html=True)