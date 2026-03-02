from geopy.geocoders import Nominatim
import time

high_risk_zones = [
    {"name": "Crime Hotspot 1", "lat": 34.17, "lon": -118.59, "radius_m": 700},
    {"name": "Crime Hotspot 2", "lat": 34.27, "lon": -118.49, "radius_m": 700},
    {"name": "Crime Hotspot 3", "lat": 34.19, "lon": -118.53, "radius_m": 700},
    {"name": "Crime Hotspot 4", "lat": 34.08, "lon": -118.38, "radius_m": 700},
    {"name": "Crime Hotspot 5", "lat": 34.18, "lon": -118.48, "radius_m": 700},
    {"name": "Crime Hotspot 6", "lat": 34.18, "lon": -118.57, "radius_m": 700},
    {"name": "Crime Hotspot 7", "lat": 34.27, "lon": -118.44, "radius_m": 700},
    {"name": "Crime Hotspot 8", "lat": 34.05, "lon": -118.46, "radius_m": 700},
    {"name": "Crime Hotspot 9", "lat": 34.06, "lon": -118.2, "radius_m": 700},
    {"name": "Crime Hotspot 10", "lat": 33.96, "lon": -118.27, "radius_m": 700},
]

geolocator = Nominatim(user_agent="la-risk-zones")

for zone in high_risk_zones:
    location = geolocator.reverse((zone["lat"], zone["lon"]), language="en")
    if location:
        address = location.raw.get("address", {})
        short_name = (
            address.get("neighbourhood")
            or address.get("suburb")
            or address.get("city_district")
            or address.get("town")
            or zone["name"]
        )
        zone["name"] = short_name
    time.sleep(1)

print(high_risk_zones)