import subprocess
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
from load_pref_party_votes import load_pref_party_votes
from load_pref_turnout import load_voter_turnout

pd.set_option('display.max_columns', None)

ROOT = Path(__file__).resolve().parents[2]  # election-map/
RAW = ROOT / "pipeline" / "data"
OUT = ROOT / "public" / "tiles"
TMP = RAW / "tmp"
SCRIPTS = Path(__file__).resolve().parent # election-map/pipeline/scripts/

TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

pref_geom_path = RAW / "N03-20260101_GML/N03-20260101_prefecture.geojson"
pref_municipality_path = RAW / "N03-20260101_GML/N03-20260101.geojson"
voter_turnout_single_path = RAW / "election_data" / "20260802_voter_turnout_pref_single.xlsx"
voter_turnout_proportional_path = RAW / "election_data" / "20260802_voter_turnout_pref_proportional.xlsx"
party_votes_by_pref_single_path = RAW / "election_data" / "20260802_party_votes_by_pref_single.xlsx"
party_votes_by_pref_district_proportional_path = RAW / "election_data" / "20260802_party_votes_by_pref_district_proportional.xlsx"

df_pref_turnout = load_voter_turnout(voter_turnout_single_path, voter_turnout_proportional_path)
df_pref_party_votes = load_pref_party_votes(party_votes_by_pref_single_path, party_votes_by_pref_district_proportional_path)

df_pref_voting_data = df_pref_turnout.merge(df_pref_party_votes, on="pref_name")

print("loading prefecture geometry data...")
gdf_pref_geom = gpd.read_file(pref_geom_path)

# Calculate bbox based on all polygons that have the same prefecture name
MAINLAND_ONLY = {"東京都"}
b = gdf_pref_geom.bounds
pref_bounds = b.groupby(gdf_pref_geom["N03_001"]).agg(
    minx=("minx", "min"),
    miny=("miny", "min"),
    maxx=("maxx", "max"),
    maxy=("maxy", "max"),
)

area = gdf_pref_geom.to_crs(6691).area                         # m², JGD2011 / UTM 54N
largest_idx = area.groupby(gdf_pref_geom["N03_001"]).idxmax()  # row of largest polygon per prefecture
for pref in MAINLAND_ONLY:
    pref_bounds.loc[pref] = b.loc[largest_idx[pref]].values

bbox_map = pref_bounds.apply(tuple, axis=1)
gdf_pref_geom["pref_bbox"] = gdf_pref_geom["N03_001"].map(bbox_map)

print("merging data...")
merged_df = gdf_pref_geom.merge(df_pref_voting_data, left_on="N03_001", right_on="pref_name")
print("writing to tmp fgb file...")
fgb_path = TMP / "pref_turnout.fgb"
merged_df.to_file(fgb_path, driver="FlatGeobuf")

print("creating tiles with tippecanoe...")
subprocess.run(
    [SCRIPTS / "utils" / "simplify.sh", fgb_path, OUT / "boundaries_jp.pmtiles"],
    check=True,
)
