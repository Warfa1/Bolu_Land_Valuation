# A GIS and ML-Based Land Parcel Valuation System for Decision Support
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24657976.svg)](https://doi.org/10.5281/zenodo.24657976)

**Course:** CME434 Geographic Information Systems, Karabük University  
**Supervisor:** Dr. Öğr. Üyesi Sohaib K. M. Abujayyab

## Group Members
- Yusuf Abdinasir Warfa — 2210213622
- Abdirizak Hashim Ali — 2210213569
- Muruts Tsegu Gebretsadik — 2210205569

## Hosted Web GIS Application
https://bolulandvaluation-eaz7abcuet8dxvyxd5du2i.streamlit.app

## Project Overview
This project estimates land value (TL/m²) in Bolu, Türkiye using a spatial regression dataset with 44 features (ad details, Google Earth Engine remote-sensing indices, ESA WorldCover built-up share / land cover, and OpenStreetMap accessibility distances). We compared Random Forest, XGBoost, and LightGBM using 5-fold spatial block cross-validation (KMeans blocks on lat/lon), tuned hyperparameters with GridSearchCV, and explained the best model (RandomForest) with SHAP. Results are published in this open-source repository and a hosted Streamlit web application.

## Repository Contents
- `app-2.py` — Streamlit Decision Support System (DSS) application.
- `best_model_v3.pkl` — final trained RandomForest model bundle (`model`, `features`, metadata) trained on locally sampled raster features (v4).
- `regression_dataset.csv` — final spatial regression dataset (v4, 300 rows, 50 columns, 0 NaNs).
- `requirements.txt` — required Python libraries for the app.
- `backend/` — bundled local vector and raster feature layers used at runtime (`osm_*.gpkg`, `bolu_*_100m.tif`, `worldcover_*.tif`), with `backend/README.md` documenting resolution and consistency.
- `data/` — `data_dictionary.md`, `value_points.gpkg/.shp/.geojson/.csv`, `regression_dataset_v4_predictions.csv`.
- `figures/` — `lisa_map.png`, `shap_summary.png`, `model_comparison.csv`, `land_value_map.png`.
- `Untitled9.ipynb` — notebook with feature preparation and model retraining code.

## Data and privacy
The public repository contains only model variables (coordinates, prices, m², zoning, date). Raw listing URLs and İlan No are kept in the private report appendix, not on GitHub.

## Data Dictionary
See `data/data_dictionary.md` for full feature descriptions, sources, dates, resolutions, and sampling/consistency notes.
