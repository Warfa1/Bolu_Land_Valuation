import streamlit as st
import pandas as pd
import numpy as np
import joblib
import folium
from streamlit_folium import st_folium
from datetime import datetime
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from shapely.geometry import Point
import geopandas as gpd
import rasterio
import os

st.set_page_config(page_title="Bolu Land Valuation DSS", page_icon="🏞️", layout="wide")

# ============================================================
# STYLE ONLY (no logic): custom CSS + header + disclaimer
# ============================================================
st.markdown(
    """
<style>
.block-container { padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1250px; }
h1, h2, h3 { letter-spacing: -0.01em; }
h2 { color: #164e7d; border-bottom: 2px solid rgba(22,78,125,0.18); padding-bottom: 0.35rem; }
h3 { color: #1d6aa5; }
.hero {
    background: linear-gradient(135deg, #123f66 0%, #1d6aa5 60%, #2e8bc0 100%);
    color: #ffffff;
    padding: 1.6rem 1.9rem 1.4rem 1.9rem;
    border-radius: 16px;
    box-shadow: 0 8px 24px rgba(18,63,102,0.25);
    margin-bottom: 1rem;
}
.hero .kicker { font-size: 0.78rem; letter-spacing: 0.14em; text-transform: uppercase; opacity: 0.8; font-weight: 600; }
.hero .title { font-size: 2.1rem; font-weight: 800; line-height: 1.15; margin: 0.25rem 0 0.35rem 0; }
.hero .sub { font-size: 0.98rem; opacity: 0.92; margin-bottom: 0.9rem; }
.hero .chips { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-bottom: 0.7rem; }
.hero .chip {
    background: rgba(255,255,255,0.16);
    border: 1px solid rgba(255,255,255,0.28);
    padding: 0.28rem 0.7rem;
    border-radius: 999px;
    font-size: 0.82rem;
}
.hero .sup { font-size: 0.88rem; opacity: 0.92; }
.disclaimer {
    background: rgba(183,100,20,0.10);
    border-left: 5px solid #b76414;
    padding: 0.7rem 1rem;
    border-radius: 8px;
    font-size: 0.92rem;
    margin-bottom: 0.6rem;
}
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 2px solid rgba(22,78,125,0.15); }
.stTabs [data-baseweb="tab"] {
    height: 46px;
    padding: 0 18px;
    border-radius: 10px 10px 0 0;
    background: rgba(22,78,125,0.06);
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(180deg, #1d6aa5, #164e7d) !important;
    color: #ffffff !important;
}
.stTabs [aria-selected="true"] p { color: #ffffff !important; }
.stTabs [data-baseweb="tab-highlight"] { display: none; }
.stButton > button, .stDownloadButton > button {
    background: linear-gradient(180deg, #1d6aa5, #164e7d);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 0.55rem 1.3rem;
    font-weight: 600;
    box-shadow: 0 3px 10px rgba(22,78,125,0.25);
    transition: transform 0.08s ease, box-shadow 0.15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 14px rgba(22,78,125,0.32);
    color: #ffffff;
    border: none;
}
div[data-testid="stAlert"] { border-radius: 12px; }
div[data-testid="stDataFrame"] { border: 1px solid rgba(22,78,125,0.18); border-radius: 12px; overflow: hidden; }
div[data-testid="stNumberInput"], div[data-testid="stSelectbox"], div[data-testid="stSlider"] { padding-bottom: 0.2rem; }
iframe { border-radius: 14px; border: 1px solid rgba(22,78,125,0.2); }
hr { margin: 1.2rem 0; }
.footer {
    text-align: center;
    font-size: 0.85rem;
    opacity: 0.85;
    padding: 0.8rem 0 0.2rem 0;
}
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="hero">
<div class="kicker">CME434 · Geographic Information Systems · Karabük University</div>
<div class="title">Bolu Land Parcel Valuation System</div>
<div class="sub">GIS and machine-learning decision support for land value in Bolu Province, Türkiye</div>
<div class="chips">
<span class="chip">👤 Yusuf Abdinasir Warfa · 2210213622</span>
<span class="chip">👤 Muruts Tsegu Gebretsadik · 2210205569</span>
<span class="chip">👤 Abdirizak Hashim Ali · 2210213569</span>
</div>
<div class="sup"><b>Supervisor:</b> Dr. Öğr. Üyesi Sohaib K. M. Abujayyab</div>
</div>
<div class="disclaimer">⚠️ <b>Disclaimer:</b> The results are guidance only and not an official appraisal by a licensed valuation expert.</div>
""",
    unsafe_allow_html=True,
)

# ============================================================
# LOGIC (unchanged) + heatmap data load
# ============================================================
@st.cache_data
def load_data():
    return pd.read_csv('regression_dataset.csv')

@st.cache_resource
def load_model_bundle():
    return joblib.load('best_model_v3.pkl')

@st.cache_data
def load_grid():
    p = "grid_predictions.csv"
    return pd.read_csv(p) if os.path.exists(p) else None

df = load_data()
bundle = load_model_bundle()
grid_df = load_grid()

if isinstance(bundle, dict):
    model = bundle['model']
    feature_cols = bundle['features']
else:
    model = bundle
    feature_cols = list(model.feature_names_in_) if hasattr(model, "feature_names_in_") else None

def clean_zoning_label(col):
    low = col.lower()
    if "bah" in low:
        return "Bağ & Bahçe"
    if "konut" in low and "ticari" in low:
        return "Ticari + Konut"
    if "turizm" in low:
        return "Turizm + Konut"
    if "ticari" in low:
        return "Ticari"
    if "villa" in low:
        return "Villa"
    if "sanayi" in low:
        return "Sanayi"
    if "tarla" in low and "ba" in low:
        return "Tarla + Bağ"
    if "tarla" in low:
        return "Tarla"
    if "konut" in low:
        return "Konut"
    if "sa" in low and "l" in low:
        return "Sağlık"
    return col.replace("imar_durumu_", "")

def clean_ilce_label(col):
    low = col.lower()
    if "gerede" in low:
        return "Gerede"
    if "mengen" in low:
        return "Mengen"
    if "merkez" in low:
        return "Merkez"
    if "mudurnu" in low:
        return "Mudurnu"
    if "seben" in low:
        return "Seben"
    if "yeni" in low:
        return "Yeniçağa"
    if "g" in low and "yn" in low:
        return "Göynük"
    if "br" in low and "sc" in low:
        return "Kıbrıscık"
    return col.replace("ilce_", "")

def clean_label(s):
    if s.startswith("imar_durumu_"):
        return clean_zoning_label(s)
    if s.startswith("ilce_"):
        return clean_ilce_label(s)
    return s

def predict_unit(df_rows):
    if feature_cols is None:
        return np.expm1(model.predict(df_rows)) if len(df_rows.shape) > 1 else np.expm1(model.predict(df_rows.to_frame().T))
    X = df_rows[feature_cols].apply(pd.to_numeric, errors='coerce').fillna(0)
    if X.ndim == 1:
        X = X.to_frame().T
    pred_log = model.predict(X)
    return np.expm1(pred_log)

def zoning_options():
    opts = ["All"]
    for c in df.columns:
        if c.startswith("imar_durumu_"):
            opts.append(clean_zoning_label(c))
    return opts

BACKEND = "backend"

@st.cache_resource
def load_osm_layers():
    layers = {}
    for name in ["osm_hospitals.gpkg","osm_schools.gpkg","osm_parks.gpkg","osm_main_roads.gpkg","osm_rivers.gpkg"]:
        p = os.path.join(BACKEND, name)
        if os.path.exists(p):
            g = gpd.read_file(p)
            g = g[g.geometry.notna()]
            if g.crs is None:
                g = g.set_crs("EPSG:32636")
            else:
                g = g.to_crs("EPSG:32636")
            layers[name] = g[["geometry"]]
        else:
            layers[name] = None
    return layers

@st.cache_resource
def load_rasters():
    rasters = {}
    for name in ["bolu_indices_100m.tif","bolu_dem_slope_100m.tif","bolu_nightlights.tif",
                 "worldcover_built_up_share_100m.tif","worldcover_class_100m.tif"]:
        p = os.path.join(BACKEND, name)
        rasters[name] = p if os.path.exists(p) else None
    return rasters

def sample_raster(path, lon, lat, band=1):
    if path is None:
        return np.nan
    with rasterio.open(path) as src:
        vals = list(src.sample([(lon, lat)], indexes=[band]))
        if not vals:
            return np.nan
        v = np.asarray(vals[0]).ravel()
        if v.size == 0:
            return np.nan
        v = float(v[0])
        if src.nodata is not None and v == src.nodata:
            return np.nan
        return v

def compute_local_features(lat, lon, osm_layers, rasters, df_train):
    pt = gpd.GeoSeries([Point(lon, lat)], crs="EPSG:4326").to_crs("EPSG:32636").iloc[0]
    cc = gpd.GeoSeries([Point(31.6061, 40.7333)], crs="EPSG:4326").to_crs("EPSG:32636").iloc[0]
    out = {}
    out["dist_city_center_km"] = float(pt.distance(cc) / 1000.0)
    def d(name):
        g = osm_layers.get(name)
        if g is None or len(g) == 0:
            return np.nan
        return float(g.geometry.distance(pt).min() / 1000.0)
    out["dist_hospital_km"] = d("osm_hospitals.gpkg")
    out["dist_school_km"] = d("osm_schools.gpkg")
    out["dist_park_km"] = d("osm_parks.gpkg")
    out["dist_main_road_km"] = d("osm_main_roads.gpkg")
    out["dist_river_km"] = d("osm_rivers.gpkg")
    out["osm_missing"] = 0

    def fill_med(col, v):
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return float(df_train[col].median())
        return float(v)

    idx = rasters.get("bolu_indices_100m.tif")
    out["GEE_NDVI"] = fill_med("GEE_NDVI", sample_raster(idx, lon, lat, 1))
    out["GEE_NDBI"] = fill_med("GEE_NDBI", sample_raster(idx, lon, lat, 2))
    out["GEE_MNDWI"] = fill_med("GEE_MNDWI", sample_raster(idx, lon, lat, 3))
    dem = rasters.get("bolu_dem_slope_100m.tif")
    out["GEE_Elevation"] = fill_med("GEE_Elevation", sample_raster(dem, lon, lat, 1))
    out["GEE_Slope"] = fill_med("GEE_Slope", sample_raster(dem, lon, lat, 2))
    out["GEE_Nightlights"] = fill_med("GEE_Nightlights", sample_raster(rasters.get("bolu_nightlights.tif"), lon, lat, 1))
    out["built_up_share"] = fill_med("built_up_share", sample_raster(rasters.get("worldcover_built_up_share_100m.tif"), lon, lat, 1))

    lc_val = sample_raster(rasters.get("worldcover_class_100m.tif"), lon, lat, 1)
    if lc_val is None or np.isnan(lc_val) or lc_val == 0:
        lc_int = int(df_train["land_cover_class"].mode().iloc[0])
    else:
        lc_int = int(round(lc_val))
    out["land_cover_class"] = lc_int
    for cls in [10, 30, 40, 50]:
        out[f"landcover_{cls}"] = 1 if lc_int == cls else 0
    return out

try:
    df = df.copy()
    df["pred_unit_tl_m2"] = predict_unit(df)
except Exception:
    df["pred_unit_tl_m2"] = np.nan

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🗺️ Map & Search",
    "💰 Fair Price Check",
    "🌍 Scenario Simulation",
    "📊 Price Index",
    "⚙️ Model Retrain"
])

# ---------------- TAB 1 ----------------
with tab1:
    st.header("Search & Visualize Listings")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        max_price = st.slider("Max Budget (TL)", int(df['fiyat_tl'].min()), int(df['fiyat_tl'].max()), int(df['fiyat_tl'].max()/2))
    with col2:
        min_area = st.slider("Min Area (m²)", int(df['m2'].min()), int(df['m2'].max()), 500)
    with col3:
        imar_filter = st.selectbox("Filter by Zoning", zoning_options())
    with col4:
        value_class_filter = st.selectbox("Filter by Value Class", ["All", "Low", "Medium", "High"])

    filtered_df = df[(df['fiyat_tl'] <= max_price) & (df['m2'] >= min_area)].copy()

    if imar_filter != "All":
        match_col = None
        for c in df.columns:
            if c.startswith("imar_durumu_") and clean_zoning_label(c) == imar_filter:
                match_col = c
                break
        if match_col and match_col in filtered_df.columns:
            filtered_df = filtered_df[filtered_df[match_col] == 1]

    q1, q2 = df['unit_tl_m2'].quantile([0.33, 0.66])
    filtered_df['value_class'] = np.where(filtered_df['unit_tl_m2'] <= q1, 'Low',
                                  np.where(filtered_df['unit_tl_m2'] <= q2, 'Medium', 'High'))
    if value_class_filter != "All":
        filtered_df = filtered_df[filtered_df['value_class'] == value_class_filter]

    best_value = filtered_df.sort_values('unit_tl_m2').head(10)

    show_heat = st.checkbox("Show predicted heatmap surface", value=True, key="heat_surface")

    m = folium.Map(location=[40.73, 31.60], zoom_start=9)

    if show_heat and os.path.exists("heatmap_surface.png"):
        import json
        with open("heatmap_breaks.json") as f:
            meta = json.load(f)
        bounds = meta["bounds"]
        folium.raster_layers.ImageOverlay(
            image="heatmap_surface.png",
            bounds=[[bounds[1], bounds[0]], [bounds[3], bounds[2]]],
            opacity=0.85,
            interactive=False,
            zindex=1,
        ).add_to(m)
    if os.path.exists("bolu_boundary.geojson"):
        folium.GeoJson(
            "bolu_boundary.geojson",
            name="Bolu boundary",
            style_function=lambda x: {"color": "black", "weight": 2, "fillOpacity": 0},
        ).add_to(m)

    color_map = {'Low': 'green', 'Medium': 'orange', 'High': 'red'}
    for idx, row in filtered_df.iterrows():
        zcol = "Unknown"
        for c in df.columns:
            if c.startswith("imar_durumu_") and row.get(c) == 1:
                zcol = clean_zoning_label(c)
                break
        folium.CircleMarker(
            location=[row['lat'], row['lon']],
            radius=5,
            popup=(f"<b>Listing {int(row.get('point_id', idx))}</b><br>"
                   f"Price: {row['fiyat_tl']:,.0f} TL<br>"
                   f"Area: {row['m2']:,.0f} m²<br>"
                   f"Zoning: {zcol}<br>"
                   f"Unit TL/m²: {row['unit_tl_m2']:,.0f}<br>"
                   f"Predicted TL/m²: {row['pred_unit_tl_m2']:,.0f}<br>"
                   f"Value class: {row['value_class']}"),
            color=color_map.get(row['value_class'], 'blue'),
            fill=True,
            fill_opacity=0.8
        ).add_to(m)

    map_data = st_folium(m, width=900, height=550, key="main_map")

    if os.path.exists("heatmap_breaks.json"):
        import json
        with open("heatmap_breaks.json") as f:
            breaks = json.load(f)["breaks"]
        cols = ["#ffffb2","#fecc5c","#fd8d3c","#f03b20","#bd0026"]
        legend = ""
        for i in range(len(breaks)-1):
            legend += f'<span style="background:{cols[i]};padding:2px 10px;margin-right:4px;border-radius:3px;"></span>{breaks[i]:,.0f}–{breaks[i+1]:,.0f} &nbsp;&nbsp;'
        st.markdown(f"**Predicted land value (TL/m²):** {legend}", unsafe_allow_html=True)

    if map_data and map_data.get("last_clicked"):
        click_lat = map_data["last_clicked"]["lat"]
        click_lon = map_data["last_clicked"]["lng"]

        if not (40.10 <= click_lat <= 41.20 and 30.50 <= click_lon <= 32.50):
            st.error(f"Clicked point ({click_lat:.4f}, {click_lon:.4f}) is outside Bolu province (lat 40.1–41.2, lon 30.5–32.5). Please click inside Bolu.")
        else:
            distances = ((df['lat'] - click_lat)**2 + (df['lon'] - click_lon)**2)**0.5
            nearest_idx = distances.idxmin()
            features = df.iloc[nearest_idx].copy()

            osm_layers = load_osm_layers()
            rasters = load_rasters()
            local_feats = compute_local_features(click_lat, click_lon, osm_layers, rasters, df)
            for k, v in local_feats.items():
                if k in features.index:
                    features[k] = v

            X_click = features[feature_cols].to_frame().T if feature_cols else pd.DataFrame([features])
            X_click = X_click.apply(pd.to_numeric, errors='coerce').fillna(0)
            pred_log = model.predict(X_click)[0]
            pred_unit = np.expm1(pred_log)
            st.success(f"Clicked location: {click_lat:.4f}, {click_lon:.4f} — Predicted land value: {pred_unit:,.0f} TL/m²")
            st.caption("OSM distances and GEE/WorldCover features computed locally from bundled backend layers; ad details (m2, imar, etc.) use the nearest listing as a proxy.")

    st.write(f"Showing {len(filtered_df)} listings.")

    st.subheader("Best-value options (lowest asking TL/m²)")
    st.dataframe(best_value[['point_id', 'lat', 'lon', 'm2', 'fiyat_tl', 'unit_tl_m2', 'pred_unit_tl_m2', 'value_class']].head(10))

    st.download_button(
        "Download filtered results (CSV)",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="bolu_filtered_results.csv",
        mime="text/csv"
    )

# ---------------- TAB 2 ----------------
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
        imar_in = st.selectbox("İmar Durumu (Zoning)", [o for o in zoning_options() if o != "All"][:10] or ["Konut"])

    if st.button("Check Price"):
        if not (40.10 <= lat_in <= 41.20 and 30.50 <= lon_in <= 32.50):
            st.error("Coordinates outside Bolu bbox (lat 40.1–41.2, lon 30.5–32.5).")
        else:
            distances = ((df['lat'] - lat_in)**2 + (df['lon'] - lon_in)**2)**0.5
            nearest_idx = distances.idxmin()
            features = df.iloc[nearest_idx].copy()
            features['m2'] = m2_input

            osm_layers = load_osm_layers()
            rasters = load_rasters()
            local_feats = compute_local_features(lat_in, lon_in, osm_layers, rasters, df)
            for k, v in local_feats.items():
                if k in features.index:
                    features[k] = v

            for col in features.index:
                if col.startswith('imar_durumu_'):
                    features[col] = 0

            chosen_col = None
            for c in df.columns:
                if c.startswith("imar_durumu_") and clean_zoning_label(c) == imar_in:
                    chosen_col = c
                    break
            if chosen_col and chosen_col in features.index:
                features[chosen_col] = 1

            X_input = features[feature_cols].to_frame().T if feature_cols else pd.DataFrame([features])
            X_input = X_input.apply(pd.to_numeric, errors='coerce').fillna(0)

            pred_log = model.predict(X_input)[0]
            pred_unit = np.expm1(pred_log)
            pred_total = pred_unit * m2_input
            diff_pct = ((ask_price - pred_total) / pred_total) * 100

            st.write(f"**Predicted unit value:** {pred_unit:,.0f} TL/m²")
            st.write(f"**Predicted total value:** {pred_total:,.0f} TL")

            if diff_pct > 15:
                st.error(f"🚨 OVERPRICED by {diff_pct:.1f}%")
            elif diff_pct < -15:
                st.success(f"🎉 UNDERPRICED by {-diff_pct:.1f}%")
            else:
                st.info(f"✅ FAIR PRICE (Within ±15%)")

            res = pd.DataFrame([{
                "lat": lat_in, "lon": lon_in, "m2": m2_input, "zoning": imar_in,
                "asking_price": ask_price, "pred_unit_tl_m2": pred_unit,
                "pred_total_tl": pred_total, "diff_pct": diff_pct
            }])
            st.download_button("Download this result (CSV)",
                               data=res.to_csv(index=False).encode("utf-8"),
                               file_name="fair_price_result.csv",
                               mime="text/csv")

# ---------------- TAB 3 ----------------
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

# ---------------- TAB 4 ----------------
with tab4:
    st.header("Land Price Index (Median = 100)")
    st.write("Price index by district (ilçe), based on median unit TL/m². Index 100 = study-area median.")

    ilce_cols = [c for c in df.columns if c.startswith('ilce_')]
    if ilce_cols:
        df['ilce_name'] = df[ilce_cols].idxmax(axis=1).map(clean_ilce_label)
    else:
        df['ilce_name'] = "Unknown"

    overall_median = df['unit_tl_m2'].median()
    idx_by_ilce = df.groupby('ilce_name')['unit_tl_m2'].median() / overall_median * 100
    idx_by_ilce = idx_by_ilce.sort_values(ascending=False)

    centroids = df.groupby('ilce_name')[['lat', 'lon']].mean().reset_index()
    centroids = centroids.merge(idx_by_ilce.rename('index').reset_index(), on='ilce_name', how='left')

    m2 = folium.Map(location=[40.73, 31.60], zoom_start=9)

    def color_for(idx):
        if idx >= 150:
            return "darkred"
        elif idx >= 100:
            return "red"
        elif idx >= 70:
            return "orange"
        elif idx >= 40:
            return "lightgreen"
        else:
            return "green"

    for _, r in centroids.iterrows():
        folium.CircleMarker(
            location=[r['lat'], r['lon']],
            radius=14,
            popup=f"<b>{r['ilce_name']}</b><br>Index: {r['index']:.0f} (median=100)",
            color="black",
            weight=1,
            fill=True,
            fill_color=color_for(r['index']),
            fill_opacity=0.8
        ).add_to(m2)

    st_folium(m2, width=900, height=500, key="price_index_map")

    st.markdown(
        "**Legend (study-area median = 100):** "
        "🟥 High (≥150) · 🔴 Above median (100–149) · 🟠 Moderate (70–99) · 🟢 Low (40–69) · 🟩 Very low (<40)"
    )

    idx_by_ilce.index = idx_by_ilce.index.astype(str)
    st.bar_chart(idx_by_ilce)
    st.write("Index > 100 means more expensive than the study area median.")

    st.download_button(
        "Download price index table (CSV)",
        data=idx_by_ilce.reset_index().rename(columns={'unit_tl_m2': 'price_index'}).to_csv(index=False).encode("utf-8"),
        file_name="price_index_by_district.csv",
        mime="text/csv"
    )

# ---------------- TAB 5 ----------------
with tab5:
    st.header("Upload New Data & Retrain Model")
    st.write("Upload new listings CSV. Required columns: lat, lon, m2, unit_tl_m2 (and ideally all feature columns).")

    uploaded_file = st.file_uploader("Upload new listings (CSV)", type="csv")
    if uploaded_file is not None:
        try:
            new_data = pd.read_csv(uploaded_file)
        except Exception as e:
            st.error(f"Could not read CSV: {e}")
            new_data = None

        if new_data is not None:
            st.write("New Data Preview:", new_data.head())

            required = ["lat", "lon", "m2", "unit_tl_m2"]
            missing = [c for c in required if c not in new_data.columns]
            if missing:
                st.error(f"Missing required columns: {missing}")
            else:
                lat_ok = new_data['lat'].between(40.1, 41.2).all()
                lon_ok = new_data['lon'].between(30.5, 32.5).all()
                if not (lat_ok and lon_ok):
                    st.error("Coordinates outside Bolu bbox (lat 40.1–41.2, lon 30.5–32.5).")
                else:
                    for c in (feature_cols or []):
                        if c not in new_data.columns:
                            new_data[c] = 0

                    old_r2 = r2_score(df['unit_tl_m2'], predict_unit(df)) if len(df) > 1 else np.nan

                    if st.button("Retrain Model"):
                        combined = pd.concat([df, new_data], ignore_index=True)
                        y_comb = np.log1p(combined['unit_tl_m2'].values)
                        X_comb = combined[feature_cols].apply(pd.to_numeric, errors='coerce').fillna(0)
                        new_model = RandomForestRegressor(n_estimators=300, random_state=42)
                        new_model.fit(X_comb, y_comb)
                        new_pred = np.expm1(new_model.predict(new_data[feature_cols].apply(pd.to_numeric, errors='coerce').fillna(0)))
                        new_r2 = r2_score(new_data['unit_tl_m2'], new_pred) if len(new_data) > 1 else np.nan

                        st.success(f"Model retrained successfully! Version {datetime.now().strftime('%Y%m%d_%H%M')}")
                        st.write(f"Accuracy before (R² on existing data): {old_r2:.3f}")
                        st.write(f"Accuracy after (R² on uploaded data): {new_r2:.3f}")
                        st.write("Updated model is kept in this session; export or redeploy if you want it permanent.")
st.markdown("---")
st.markdown(
    '<div class="footer">⚠️ Disclaimer: The results are guidance only and not an official appraisal by a licensed valuation expert.<br>'
    'CME434 · Karabük University · Bolu Land Parcel Valuation System</div>',
    unsafe_allow_html=True,
)
