Geographic Data Science Lab: LSOA Spatial Analysis

A GeoPandas pipeline that links point data to ONS 2021 LSOA boundaries (England & Wales) and produces a neighbourhood-level dataset and map.

What it does

	1.	Cleans the point data: drops missing or non-numeric coordinates, points outside England & Wales, and duplicates
	2.	Reprojects both layers to British National Grid (EPSG:27700), so areas and distances are in metres
	3.	Spatial join: assigns each point to the LSOA it falls within
	4.	Aggregates to a count and density (per km²) for each LSOA
	5.	Validates the result: unique LSOA codes, point totals that reconcile, and the match rate
	6.	Outputs lsoa_metrics.csv, lsoa_metrics.gpkg and lsoa_map.png (a quantile choropleth)

Data

	•	LSOA 2021 boundaries (BSC): ONS Open Geography Portal
	•	Any CSV of points with longitude/latitude, e.g. police.uk street crime

Usage

pip install geopandas pandas matplotlib mapclassify
python lsoa_spatial_starter.py --lsoa lsoa_2021.gpkg --points points.csv \
       --lon Longitude --lat Latitude --region Liverpool --out results

Option	Description
--lsoa	LSOA boundaries (.gpkg / .geojson / .shp)
--points	CSV of points
--lon, --lat	Names of the coordinate columns
--region	Optional filter on LSOA name (e.g. Liverpool)
--out	Output folder (default results)
-v	Show the full traceback when something fails

Error handling

Gives a clear message for missing or empty files, missing columns, swapped lon/lat, a region that matches no LSOAs, a spatial join with no matches, and output folders that can't be written to.

Exit codes: 0 success · 1 data error · 2 missing dependency · 3 output error

Next step

Extend the pipeline from points to shoreline change: calculate erosion and accretion rates along coastal transects and aggregate them to coastal LSOAs.

## Data source and retrieval

No data is bundled with this repository and nothing is downloaded automatically. Both inputs are user-supplied files retrieved manually before a run:

- LSOA 2021 boundaries (England and Wales, BSC generalised) from the ONS Open Geography Portal at https://geoportal.statistics.gov.uk - search for "LSOA 2021 Boundaries EW BSC" and download the GeoPackage or GeoJSON.
- A point CSV with longitude and latitude columns, for example police.uk street crime data from https://data.police.uk/data/.

Because retrieval is manual, record the download date and the exact boundary vintage alongside any results you publish. Outputs (`lsoa_metrics.csv`, `lsoa_metrics.gpkg`, `lsoa_map.png`) reflect the files supplied to that run, not a live source.

## Error handling

Inputs are checked before analysis: missing, empty or wrongly-typed files, missing LSOA code or name columns, missing coordinate columns, and a region filter matching no LSOAs all stop the run with a clear message. Missing or non-numeric coordinates, points outside the England and Wales bounding box, and duplicates are dropped with counts logged; if no points fall inside the box, the message flags possibly swapped longitude and latitude. Invalid LSOA geometries are repaired, duplicate LSOA codes are dissolved, and a spatial join with no matches is an error. The run validates unique LSOA codes and that counted points reconcile with joined points. Exit codes: 0 success, 1 data error, 2 missing dependency, 3 output error. A map-drawing failure does not lose the CSV and GeoPackage outputs.

## Error analysis and limitations

- BSC boundaries are generalised, so points very near an LSOA edge can be assigned to a neighbouring area. The join uses the "within" predicate, so points exactly on a shared boundary may match no LSOA; the logged match rate shows how many points were assigned, and a rate under 50 percent is flagged with a warning.
- The England and Wales bounding box is a rough guard against swapped or garbage coordinates, not a coastline: it can keep points just outside the border and is not a substitute for checking the source.
- Density per km2 inherits the completeness and reporting bias of the supplied point data (for example, recorded crime reflects reporting and recording practice), so it compares recorded points, not underlying incidence, and supports no causal claim.
- The region filter is a substring match on LSOA name, which can include similarly named areas outside the intended place. Check the logged count of LSOAs kept.

## Tests

`tests/test_lsoa_helpers.py` covers the file and column checks and argument defaults using tiny temporary fixtures. It needs only the standard library. Note that the current CI workflow compiles the script and checks `--help`; it does not run this test file yet.

## Licence

MIT - see [LICENSE](LICENSE). Boundary and point data remain subject to their publishers' terms.
