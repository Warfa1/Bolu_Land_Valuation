# Backend local layers

OpenStreetMap layers via pyrosm (Turkey PBF), CRS EPSG:32636.
Used by the app to compute dist_* features locally for any clicked location:
- osm_hospitals.gpkg
- osm_schools.gpkg
- osm_parks.gpkg
- osm_main_roads.gpkg
- osm_rivers.gpkg

dist_city_center_km is computed from Bolu Merkez point (40.7333, 31.6061).
