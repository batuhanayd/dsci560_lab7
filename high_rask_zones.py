import pandas as pd
import requests
from io import StringIO

# set the public LA City crime dataset endpoint (CSV)
base_url = "https://data.lacity.org/resource/2nrs-mtv8.csv"

# set the time window and hotspot extraction settings
lookback_days = 365
top_n_zones = 10
grid_size_deg = 0.01
default_radius_m = 700

# choose whether to filter by selected crime categories
use_selected_categories = False

# define keywords used for crime category filtering (only used when use_selected_categories = True)
keywords = [
    "ROBBERY",
    "BURGLARY",
    "ASSAULT",
    "RAPE",
    "WEAPON",
    "SHOTS",
    "THEFT OF VEHICLE",
    "VEHICLE - STOLEN",
    "HOMICIDE",
    "KIDNAPPING"
]


def load_data():
    """
    This function loads official LA crime data from the public CSV endpoint.

    Returns:
    df: a pandas DataFrame containing raw incident records
    """
    # use Socrata query parameters to select columns and limit returned rows
    params = {
        "$select": "date_occ,lat,lon,crm_cd_desc,area_name",
        "$where": "lat IS NOT NULL AND lon IS NOT NULL",
        "$order": "date_occ DESC",
        "$limit": 50000
    }

    # send request to the public dataset endpoint
    response = requests.get(base_url, params=params, timeout=30)
    response.raise_for_status()

    # parse response text as a CSV into a DataFrame
    df = pd.read_csv(StringIO(response.text))
    return df


def preprocess_data(df):
    """
    This function cleans and filters the raw crime dataset.

    Parameters:
    df: a pandas DataFrame containing raw incident records

    Returns:
    df: a cleaned and filtered DataFrame
    lat_col: the latitude column name
    lon_col: the longitude column name
    """
    # define column names to make later code consistent and easy to update
    date_col = "date_occ"
    lat_col = "lat"
    lon_col = "lon"

    # parse date and cast coordinates to numeric values
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df[lat_col] = pd.to_numeric(df[lat_col], errors="coerce")
    df[lon_col] = pd.to_numeric(df[lon_col], errors="coerce")

    # filter the dataset to keep only the most recent lookback_days records
    cutoff = pd.Timestamp.today().normalize() - pd.Timedelta(days=lookback_days)

    df = df[df[date_col] >= cutoff]

    # keep incidents within a rough LA bounding box to remove outliers
    df = df[
        df[lat_col].between(33.6, 34.4) &
        df[lon_col].between(-118.8, -117.8)
    ]

    # optionally filter by selected crime categories using keyword matching
    if use_selected_categories:
        desc_col = "crm_cd_desc"
        pattern = "|".join(keywords)
        df = df[df[desc_col].fillna("").str.upper().str.contains(pattern, regex=True)]

    return df, lat_col, lon_col


def hotspot_grid(df, lat_col, lon_col):
    """
    This function assigns each incident to a grid cell and counts incidents per cell.

    Parameters:
    df: the cleaned and filtered DataFrame
    lat_col: the latitude column name
    lon_col: the longitude column name

    Returns:
    grouped: a DataFrame with each grid cell (lat_bin, lon_bin) and its crime_count
    """
    df = df.copy()

    # bin latitude and longitude into a coarse grid with size grid_size_deg
    df["lat_bin"] = (df[lat_col] / grid_size_deg).round() * grid_size_deg
    df["lon_bin"] = (df[lon_col] / grid_size_deg).round() * grid_size_deg

    # group by grid cells and count incidents
    grouped = (
        df.groupby(["lat_bin", "lon_bin"])
        .size()
        .reset_index(name="crime_count")
        .sort_values("crime_count", ascending=False)
    )

    return grouped


def zone_names(grouped):
    """
    This function creates readable zone names for the top hotspot grid cells.

    Parameters:
    grouped: a DataFrame with grid cells and crime_count

    Returns:
    zones: a list of dictionaries with zone name, lat, lon, radius, and crime_count
    """
    zones = []
    for _, row in grouped.head(top_n_zones).iterrows():
        # create a simple numbered name and store the center coordinate of the grid cell
        zones.append({
            "name": f"Crime Hotspot {len(zones)+1}",
            "lat": round(float(row["lat_bin"]), 4),
            "lon": round(float(row["lon_bin"]), 4),
            "radius_m": default_radius_m,
            "crime_count": int(row["crime_count"])
        })
    return zones


def out_format(zones):
    """
    This function prints high_risk_zones in a format ready to paste into the main project.

    Parameters:
    zones: a list of hotspot zone dictionaries
    """
    # print as a Python list-of-dicts for easy copy and paste
    print("\nhigh_risk_zones = [")
    for z in zones:
        print(
            f'    {{"name": "{z["name"]}", "lat": {z["lat"]}, "lon": {z["lon"]}, "radius_m": {z["radius_m"]}}},'
        )
    print("]")


def main():
    """
    This function runs the full pipeline:
    load data -> preprocess -> build hotspot grid -> generate zones -> print results.
    """
    df = load_data()
    df, lat_col, lon_col = preprocess_data(df)

    grouped = hotspot_grid(df, lat_col, lon_col)
    zones = zone_names(grouped)

    out_format(zones)


if __name__ == "__main__":
    main()