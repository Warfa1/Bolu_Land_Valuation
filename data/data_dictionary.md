# Data Dictionary — CME434 Bolu Land Valuation


**Study area:** Bolu Province, Türkiye  
**Listings collected:** 17–22 November 2026 (300 listings, manual collection)  
**CRS:** WGS84 (EPSG:4326) for lat/lon; UTM Zone 36N (EPSG:32636) for x/y


| Column | Unit | Source | Date | Resolution | Description |
|---|---|---|---|---|---|
| m2 | m² | Listing (manual) | 17–22 Nov 2026 | Per listing | Parcel area |
| fiyat_tl | TL | Listing (manual) | 17–22 Nov 2026 | Per listing | Asking price |
| kaks_emsal | ratio (FAR) | Listing / imputed 0.4 where missing | 17–22 Nov 2026 | Per listing | Floor Area Ratio (Emsal) |
| lat | degrees | Listing map pin | 17–22 Nov 2026 | Per listing | Latitude (WGS84) |
| lon | degrees | Listing map pin | 17–22 Nov 2026 | Per listing | Longitude (WGS84) |
| unit_tl_m2 | TL/m² | Derived: fiyat_tl / m2 | 17–22 Nov 2026 | Per listing | Target label: asking price per m² |
| GEE_NDVI | index | Sentinel-2 SR, Google Earth Engine | 2026 | 10 m | Mean NDVI around point |
| GEE_NDBI | index | Sentinel-2 SR, Google Earth Engine | 2026 | 10 m | Mean NDBI around point (built-up) |
| GEE_MNDWI | index | Sentinel-2 SR, Google Earth Engine | 2026 | 10 m | Mean MNDWI around point (water) |
| GEE_Nightlights | nW/cm²/sr | VIIRS Nighttime Lights, Google Earth Engine | 2026 | ~500 m | Mean night lights around point |
| GEE_Elevation | meters | SRTM DEM, Google Earth Engine | 2026 | 30 m | Elevation |
| GEE_Slope | degrees | SRTM DEM, Google Earth Engine | 2026 | 30 m | Terrain slope |
| emsal_missing | 0/1 | Derived | — | Per listing | 1 if kaks_emsal was missing and imputed to 0.4 |
| imar_durumu_* | 0/1 | Listing (manual) | 17–22 Nov 2026 | Per listing | One-hot zoning status (Bağ & Bahçe, Konut, Sanayi, Sağlık, Tarla, Ticari, Villa, etc.) |
| tapu_durumu_Müstakil Tapulu | 0/1 | Listing (manual) | 17–22 Nov 2026 | Per listing | One-hot title deed status |
| kimden_Sahibinden | 0/1 | Listing (manual) | 17–22 Nov 2026 | Per listing | One-hot seller type (owner) |
| ilce_* | 0/1 | Listing / geocoding | 17–22 Nov 2026 | Per listing | One-hot district (ilçe) |
| x | meters | Projected from lat/lon | Computed | Per listing | UTM 36N Easting (EPSG:32636) |
| y | meters | Projected from lat/lon | Computed | Per listing | UTM 36N Northing (EPSG:32636) |