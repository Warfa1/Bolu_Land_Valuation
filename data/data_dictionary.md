# Data Dictionary — CME434 Bolu Land Valuation

**Study area:** Bolu Province, Türkiye  
**Listings collected:** 17–22 November 2026 (300 listings, manual collection)  
**CRS:** WGS84 (EPSG:4326) for lat/lon; UTM Zone 36N (EPSG:32636) for x/y

## Target
| Column | Unit | Source | Date | Resolution | Description |
|---|---|---|---|---|---|
| unit_tl_m2 | TL/m² | Derived: fiyat_tl / m2 | 17–22 Nov 2026 | Per listing | Target label: asking price per m² |

## Ad Details
| Column | Unit | Source | Date | Resolution | Description |
|---|---|---|---|---|---|
| m2 | m² | Listing (manual) | 17–22 Nov 2026 | Per listing | Parcel area |
| fiyat_tl | TL | Listing (manual) | 17–22 Nov 2026 | Per listing | Asking price |
| kaks_emsal | ratio (FAR) | Listing / imputed 0.4 where missing | 17–22 Nov 2026 | Per listing | Floor Area Ratio (Emsal) |
| emsal_missing | 0/1 | Derived | — | Per listing | 1 if kaks_emsal was missing and imputed |
| imar_durumu_* | 0/1 | Listing (manual) | 17–22 Nov 2026 | Per listing | One-hot zoning status (Konut, Tarla, Ticari, Villa, etc.) |
| tapu_durumu_Müstakil Tapulu | 0/1 | Listing (manual) | 17–22 Nov 2026 | Per listing | One-hot title deed status |
| kimden_Sahibinden | 0/1 | Listing (manual) | 17–22 Nov 2026 | Per listing | One-hot seller type (owner) |
| ilce_* | 0/1 | Listing / geocoding | 17–22 Nov 2026 | Per listing | One-hot district (ilçe) |
| gabari | text | Listing (manual) | 17–22 Nov 2026 | Per listing | Present in raw/private CSV; >90% missing (279/300), not used as model feature |

## Coordinates
| Column | Unit | Source | Date | Resolution | Description |
|---|---|---|---|---|---|
| lat | degrees | Listing map pin | 17–22 Nov 2026 | Per listing | Latitude (WGS84) |
| lon | degrees | Listing map pin | 17–22 Nov 2026 | Per listing | Longitude (WGS84) |
| x | meters | Projected from lat/lon | Computed | Per listing | UTM 36N Easting (EPSG:32636) |
| y | meters | Projected from lat/lon | Computed | Per listing | UTM 36N Northing (EPSG:32636) |
| point_id | integer | Derived | — | Per listing | Row identifier for merging |

## Remote Sensing (Google Earth Engine)
| Column | Unit | Source | Date | Resolution | Description |
|---|---|---|---|---|---|
| GEE_NDVI | index | Sentinel-2 SR, Google Earth Engine | 2026 | 10 m | Mean NDVI around point |
| GEE_NDBI | index | Sentinel-2 SR, Google Earth Engine | 2026 | 10 m | Mean NDBI around point (built-up) |
| GEE_MNDWI | index | Sentinel-2 SR, Google Earth Engine | 2026 | 10 m | Mean MNDWI around point (water) |
| GEE_Nightlights | nW/cm²/sr | VIIRS Nighttime Lights, GEE | 2026 | ~500 m | Mean night lights around point |
| GEE_Elevation | meters | SRTM DEM, GEE | 2026 | 30 m | Elevation |
| GEE_Slope | degrees | SRTM DEM, GEE | 2026 | 30 m | Terrain slope |
| built_up_share | fraction 0–1 | ESA WorldCover v200, GEE | 2021 | 10 m | Mean of built-up class (50) within 250 m buffer |
| land_cover_class | class code | ESA WorldCover v200, GEE | 2021 | 10 m | Dominant WorldCover class (10 tree, 30 grassland, 40 cropland, 50 built-up) |
| landcover_10/30/40/50 | 0/1 | Derived one-hot | 2021 | Per listing | One-hot land cover class |

## Accessibility (OpenStreetMap)
| Column | Unit | Source | Date | Resolution | Description |
|---|---|---|---|---|---|
| dist_city_center_km | km | OpenStreetMap / Bolu Merkez point | 2026 | Per listing | Distance to Bolu city center |
| dist_main_road_km | km | OpenStreetMap via pyrosm (Turkey PBF) | 2026 | Per listing | Distance to primary/secondary/tertiary road |
| dist_school_km | km | OpenStreetMap via pyrosm | 2026 | Per listing | Distance to nearest school |
| dist_hospital_km | km | OpenStreetMap via pyrosm | 2026 | Per listing | Distance to nearest hospital |
| dist_park_km | km | OpenStreetMap via pyrosm | 2026 | Per listing | Distance to nearest park |
| dist_river_km | km | OpenStreetMap via pyrosm | 2026 | Per listing | Distance to nearest river |
| osm_missing | 0/1 | Derived | — | Per listing | 1 if OSM distance was imputed (2 outlier rows) |

**Notes:**
- `fiyat_tl` is excluded from model features because it is used to derive the target.
- `x`, `y` are excluded from model features to avoid duplicating `lat`/`lon`; they are kept in the dataset for mapping.
- `land_cover_class` raw column is excluded from model features; one-hot `landcover_*` columns are used instead.
- Built-up change was not derived from WorldCover because v100 and v200 use different algorithms; VIIRS Nightlights is used as a development-intensity proxy.
- Public transport distance was not added; Bolu has no coast.
- All 300 rows retained; 2 outlier rows have OSM distances imputed with district median and flagged with `osm_missing = 1`.
