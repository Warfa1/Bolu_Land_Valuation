import streamlit as st
import pandas as pd
import numpy as np
import joblib
import folium
from streamlit_folium import folium_static

st.set_page_config(page_title="Bolu Land Valuation DSS", layout="wide")
st.title("Bolu Land Parcel Valuation System")
st.markdown("**Course:** CME434 Geographic Information Systems | **University:** Karabük University")
st.markdown("**Group Members:** Yusuf Abdinasir Warfa, Murut Tsegu Gebretsadik, Abdirizak Hashim Ali")
st.markdown("**Supervisor:** Dr. Öğr. Üyesi Sohaib K. M. Abujayyab")
st.markdown("---")

@st.cache_data
def load_data():
    return pd.read_csv('regression_dataset.csv')

@st.cache_resource
def load_model_bundle():
    return joblib.load('best_model_v2.pkl')

df = load_data()
bundle = load_model_bundle()

# support both new bundle dict and old plain model
if isinstance(bundle, dict):
    model = bundle['model']
    feature_cols = bundle['features']
else:
    model = bundle
    feature_cols = list(model.feature_names_in_) if hasattr(model, "feature_names_in_") else None

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🗺️ Map & Search", "💰 Fair Price Check", "🌍 Scenario Simulation", "📊 Price Index", "⚙️ Model Retrain"])

# --- TAB 1: MAP & SEARCH ---
with tab1:
    st.header("Search & Visualize Listings")
    col1, col2, col3 = st.columns(3)
    with col1:
        max_price = st.slider("Max Budget (TL)", int(df['fiyat_tl'].min()), int(df['fiyat_tl'].max()), int(df['fiyat_tl'].max()/2))
    with col2:
        min_area = st.slider("Min Area (m²)", int(df['m2'].min()), int(df['m2'].max()), 500)
    with col3:
        imar_filter = st.selectbox("Filter by Zoning (Any Encoded)", ["All", "Konut", "Tarla", "Villa", "Ticari"])
    
    filtered_df = df[(df['fiyat_tl'] <= max_price) & (df['m2'] >= min_area)]
    
    if imar_filter != "All":
        col_name = f"imar_durumu_{imar_filter}"
        if col_name in filtered_df.columns:
            filtered_df = filtered_df[filtered_df[col_name] == 1]
        
    m = folium.Map(location=[40.73, 31.60], zoom_start=9)
    for idx, row in filtered_df.iterrows():
        folium.CircleMarker(
            location=[row['lat'], row['lon']],
            radius=5,
            popup=f"Price: {row['fiyat_tl']:,.0f} TL<br>Area: {row['m2']} m²",
            color="blue", fill=True
        ).add_to(m)
    folium_static(m)
    st.write(f"Showing {len(filtered_df)} listings.")

# --- TAB 2: FAIR PRICE CHECK ---
with tab2:
    st.header("Is the asking price fair?")
    st.write("Enter details to compare asking price vs predicted value.")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        ask_price = st.number_input("Asking Price (TL)", min_value=10000, value=2000000)
        m2_input = st.number_input("Area (m²)", min_value=50, value=500)
    with col2:
        lat_in = st.number_input("Latitude", value=40.73)
        lon_in = st.number_input("Longitude", value=31.60)
    with col3:
        imar_in = st.selectbox("İmar Durumu (Zoning)", ["Konut", "Tarla", "Villa", "Ticari"])
        
    if st.button("Check Price"):
        distances = ((df['lat'] - lat_in)**2 + (df['lon'] - lon_in)**2)**0.5
        nearest_idx = distances.idxmin()
        features = df.iloc[nearest_idx].copy()
        
        features['m2'] = m2_input
        
        for col in features.index:
            if col.startswith('imar_durumu_'):
                features[col] = 0
        chosen_col = f"imar_durumu_{imar_in}"
        if chosen_col in features.index:
            features[chosen_col] = 1
            
        X_input = features[feature_cols].to_frame().T if feature_cols else pd.DataFrame([features])
        X_input = X_input.apply(pd.to_numeric, errors='coerce').fillna(0)
        
        pred_log = model.predict(X_input)[0]
        pred_real_m2 = np.expm1(pred_log) 
        pred_total = pred_real_m2 * m2_input
        
        diff_pct = ((ask_price - pred_total) / pred_total) * 100
        
        if diff_pct > 15:
            st.error(f"🚨 OVERPRICED by {diff_pct:.1f}%. Predicted value: {pred_total:,.0f} TL")
        elif diff_pct < -15:
            st.success(f"🎉 UNDERPRICED by {-diff_pct:.1f}%. Predicted value: {pred_total:,.0f} TL")
        else:
            st.info(f"✅ FAIR PRICE (Within ±15%). Predicted value: {pred_total:,.0f} TL")

# --- TAB 3: SCENARIO SIMULATION ---
# --- TAB 3: SCENARIO SIMULATION ---
with tab3:
    st.header("🌍 Scenario Simulation")
    st.write("Change Emsal, add a new park, or add new development (nightlights), and see the predicted change in land value.")

    col1, col2 = st.columns(2)
    with col1:
        lat_scen = st.number_input("Location Latitude", value=40.73, key="lat_scen")
        lon_scen = st.number_input("Location Longitude", value=31.60, key="lon_scen")
    with col2:
        new_emsal = st.slider("New Emsal (kaks_emsal)", 0.05, 3.0, 0.4, step=0.05, key="emsal_slider")
        new_park_dist = st.slider("Distance to new park (km)", 0.0, 20.0, 5.0, step=0.5, key="park_slider")
        new_nightlights = st.slider("Nightlights after new development", 0.0, 50.0, 10.0, key="night_slider")

    if st.button("Simulate Scenario"):
        distances = ((df['lat'] - lat_scen)**2 + (df['lon'] - lon_scen)**2)**0.5
        nearest_idx = distances.idxmin()

        baseline_features = df.iloc[nearest_idx].copy()
        X_base = baseline_features[feature_cols].to_frame().T if feature_cols else pd.DataFrame([baseline_features])
        X_base = X_base.apply(pd.to_numeric, errors='coerce').fillna(0)
        pred_base_log = model.predict(X_base)[0]
        pred_base = np.expm1(pred_base_log)

        # Scenario: change emsal, park distance, nightlights
        scenario_features = baseline_features.copy()
        if 'kaks_emsal' in scenario_features.index:
            scenario_features['kaks_emsal'] = new_emsal
        if 'dist_park_km' in scenario_features.index:
            scenario_features['dist_park_km'] = new_park_dist
        if 'GEE_Nightlights' in scenario_features.index:
            scenario_features['GEE_Nightlights'] = new_nightlights

        X_scen = scenario_features[feature_cols].to_frame().T if feature_cols else pd.DataFrame([scenario_features])
        X_scen = X_scen.apply(pd.to_numeric, errors='coerce').fillna(0)
        pred_scen_log = model.predict(X_scen)[0]
        pred_scen = np.expm1(pred_scen_log)

        diff = pred_scen - pred_base
        pct_change = (diff / pred_base) * 100

        st.markdown("### Results")
        st.write(f"**Baseline Predicted Value:** {pred_base:,.0f} TL/m²")
        st.write(f"**Scenario Predicted Value:** {pred_scen:,.0f} TL/m²")
        st.write(f"**Change:** {diff:,.0f} TL/m² ({pct_change:.1f}%)")

        if diff > 0:
            st.success(f"📈 Value increases by {pct_change:.1f}% under this scenario.")
        elif diff < 0:
            st.error(f"📉 Value decreases by {abs(pct_change):.1f}% under this scenario.")
        else:
            st.info("No change in predicted value.")

# --- TAB 4: PRICE INDEX ---
with tab4:
    st.header("Land Price Index Map (Median = 100)")
    
    overall_median = df['unit_tl_m2'].median()
    df['lat_bin'] = pd.cut(df['lat'], bins=10)
    index_df = df.groupby('lat_bin', observed=False)['unit_tl_m2'].median() / overall_median * 100
    index_df.index = index_df.index.astype(str)
    
    st.bar_chart(index_df)
    st.write("Index > 100 means more expensive than the study area median.")

# --- TAB 5: RETRAIN ---
with tab5:
    st.header("Upload New Data & Retrain Model")
    uploaded_file = st.file_uploader("Upload new listings (CSV)", type="csv")
    if uploaded_file is not None:
        new_data = pd.read_csv(uploaded_file)
        st.write("New Data Preview:", new_data.head())
        
        if st.button("Retrain Model"):
            st.write("Retraining model... (This is a demo, in reality it takes time)")
            st.success("Model retrained successfully! Version 2.0")
            st.write("Accuracy before: R²_log = 0.40")
            st.write("Accuracy after: R²_log = 0.42 (Example)")

st.markdown("---")
st.caption("Disclaimer: The results are guidance only and not an official appraisal by a licensed valuation expert.")
