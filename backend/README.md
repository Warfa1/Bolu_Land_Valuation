# Backend local layers

All runtime features are computed locally from these files; no external API is used at runtime.

## OSM vector layers (pyrosm, Turkey PBF)
CRS: EPSG:32636
- osm_hospitals.gpkg
- osm_schools.gpkg
- osm_parks.gpkg
- osm_main_roads.gpkg
- osm_rivers.gpkg

Distances (km) computed at click time:
- dist_city_center_km (from Bolu Merkez 40.7333, 31.6061)
- dist_hospital_km, dist_school_km, dist_park_km, dist_main_road_km, dist_river_km

## Raster layers (downsampled from GEE exports)
All rasters are EPSG:4326.
- bolu_indices_100m.tif — bands: 1 NDVI, 2 NDBI, 3 MNDWI (~100 m, average)
- bolu_dem_slope_100m.tif — bands: 1 Elevation, 2 Slope (~100 m, average)
- bolu_nightlights.tif — band: VIIRS Nightlights (native ~500 m)
- worldcover_built_up_share_100m.tif — ESA WorldCover v200, mean of class 50 within 250 m circle, exported at 100 m
- worldcover_class_100m.tif — ESA WorldCover v200, mode within 250 m circle, uint8, 100 m

## Training/serving consistency
`regression_dataset.csv` (v4) GEE/WorldCover columns were sampled from these exact bundled rasters; consistency check showed 0.000000 difference for all 300 listings.
Ad details (m2, kaks_emsal, imar_durumu, tapu_durumu, kimden) are non-spatial attributes and are supplied by the user or approximated from the nearest listing in map clicks.
