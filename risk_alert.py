import time
import math
import os
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# get access to ThingsBoard
tb_url = "http://3.133.117.177:8080"
tb_username = "tenant@thingsboard.org"
tb_password = "tenant"

# team menbers information, including device names and email adddresses
team_members = [
    {"name": "Shamik", 
     "device_name": "Shamik_phone", 
     "email": "shamikba@usc.edu"
    },
    {"name": "Batu", 
     "device_name": "batu_phone", 
     "email": "batuhana@usc.edu"
    },
    {"name": "Sylvie", 
     "device_name": "sylvie_phone", 
     "email": "shufench@usc.edu"}]

# set up the email server
smtp_server = "smtp.gmail.com"
smtp_port = 587

# set the email information as environment variables
sender_email = os.environ.get("SENDER_EMAIL")
sender_password =  os.environ.get("SENDER_PASSWORD")  

# define the high-risk zones in Los Angeles
high_risk_zones = [
    {'name': 'Warner Center', 'lat': 34.17, 'lon': -118.59, 'radius_m': 700}, 
    {'name': 'Granada Hills South Neighborhood Council District', 'lat': 34.27, 'lon': -118.49, 'radius_m': 700}, 
    {'name': 'Reseda', 'lat': 34.19, 'lon': -118.53, 'radius_m': 700}, 
    {'name': 'West Hollywood', 'lat': 34.08, 'lon': -118.38, 'radius_m': 700}, 
    {'name': 'Encino Neighborhood Council District', 'lat': 34.18, 'lon': -118.48, 'radius_m': 700}, 
    {'name': 'Woodland Hills-Warner Center Neighborhood Council District', 'lat': 34.18, 'lon': -118.57, 'radius_m': 700}, 
    {'name': 'Mission Hills Neighborhood Council District', 'lat': 34.27, 'lon': -118.44, 'radius_m': 700}, 
    {'name': 'Sawtelle', 'lat': 34.05, 'lon': -118.46, 'radius_m': 700}, 
    {'name': 'Lincoln Heights', 'lat': 34.06, 'lon': -118.2, 'radius_m': 700},
    {'name': 'Los Angeles', 'lat': 33.96, 'lon': -118.27, 'radius_m': 700},
    {'name': 'USC Village', 'lat': 34.03, 'lon': -118.28, 'radius_m': 700},
    ]

# set the polling interval to check menber's location (60 seconds)
poll_interval = 60

# track whether each menber is indisde high-risk zones (default to False)
zone_state = {}
for m in team_members:
    zone_state[m["name"]] = {}
    for z in high_risk_zones:
        zone_state[m["name"]][z["name"]] = False


def distance_calculation(lat1, lon1, lat2, lon2):
    """
    This function calculates the distance between two cordinates.

    Patameters:
    lat1, lon1: latitude and longitude of the first point
    lat2, lon2: latitude and longitude of the second point

    Returns:
    distance in meters between the two points
    """
    # set one latitude distance = 111320
    meters_per_lat = 111320

    # calculate the longitude distance use cosine of the mean latitude
    mean_lat = math.radians((lat1 + lat2) / 2)
    meters_per_lon = 111320 * math.cos(mean_lat)

    dx = (lon2 - lon1) * meters_per_lon
    dy = (lat2 - lat1) * meters_per_lat

    # retuen the Euclidean distance
    return math.sqrt(dx * dx + dy * dy)


def login_ThingsBoard():
    """This function logs into ThingsBoard and retuen a JWT token"""
    url = f"{tb_url}/api/auth/login"
    payload = {
        "username": tb_username,
        "password": tb_password
    }
    response = requests.post(url, json=payload, timeout=15)
    response.raise_for_status()
    return response.json()["token"]


def get_device_id(token, device_name):
    """
    This function gets corresponding device ID by device name.
    Parameters:

    token: JWT token for ThingsBoard API authentication
    device_name: the name of the device

    Returns:
    device ID
    """
    url = f"{tb_url}/api/tenant/devices?deviceName={device_name}"
    headers = {"X-Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    data = response.json()
    return data["id"]["id"]


def get_latest_location(token, device_id):
    """
    This function gets the latest location from ThingsBoard.
    
    Parameters:
    token: JWT token for ThingsBoard API authentication
    device_id: the ID of the device

    Returns:
    lat, lon: the latest latitude and longitude of the device
    """
    url = f"{tb_url}/api/plugins/telemetry/DEVICE/{device_id}/values/timeseries?keys=lat,lon"
    headers = {"X-Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    data = response.json()

    # if there is no lattude or longitude data, return None
    if "lat" not in data or "lon" not in data:
        return None, None

    # get the latest latitude and longitude values
    try:
        lat = float(data["lat"][0]["value"])
        lon = float(data["lon"][0]["value"])
        return lat, lon
    
    except (KeyError, IndexError, TypeError, ValueError):
        return None, None


def send_email(recipients, subject, body):
    """
    This function sends email to recipients
    
    Parameters:
    recipients: a list of email addresses to send the email to
    subject: the subject of the email
    body: the body content of the email
    """
    # set the sender, recipients, subject, and body of the email
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    # connect to the email server and send the email
    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(sender_email, sender_password)
    server.sendmail(sender_email, recipients, msg.as_string())
    server.quit()


def send_enter_alert(person_name, zone_name, lat, lon):
    """
    This function sends an alert email when a member enters a high-risk zone.
    Parameters:
    person_name: the name of the member who entered the zone
    zone_name: the name of the zone that was entered
    lat: the latitude of the member's location
    lon: the longitude of the member's location
    """
    recipients = []
    for m in team_members:
        if m["name"] != person_name:
            recipients.append(m["email"])

    subject = f"Safety Alert: {person_name} entered {zone_name}"
    body = f"""
            {person_name} has entered a high-risk zone in Los Angeles.

            Zone: {zone_name}
            Latitude: {lat}
            Longitude: {lon}

            This message was automatically generated by the group safety monitoring system.
            Please check in with your teammate if necessary.
            """.strip()

    send_email(recipients, subject, body)


def send_exit_alert(person_name, zone_name, lat, lon):
    """
    This function sends an alert email when a member exits a high-risk zone.
    Parameters:
    person_name: the name of the member who entered the zone
    zone_name: the name of the zone that was entered
    lat: the latitude of the member's location
    lon: the longitude of the member's location
    """
    recipients = []
    for m in team_members:
        if m["name"] != person_name:
            recipients.append(m["email"])
    
    subject = f"Safety Alert Dismissed: {person_name} left {zone_name}"
    body = f"""
            {person_name} has left a previously detected high-risk zone in Los Angeles.

            Zone: {zone_name}
            Latitude: {lat}
            Longitude: {lon}

            This message was automatically generated by the group safety monitoring system.
            The teammate is now outside the monitored risk area.
            """.strip()

    send_email(recipients, subject, body)


def check_member_zones(member_name, lat, lon):
    """
    This function checks whether one member enters or leaves any high-risk zone.

    Parameters:
    member_name: the name of the member
    lat: the current latitude of the member
    lon: the current longitude of the member
    """
    global zone_state

    # check each high-risk zone one by one
    for zone in high_risk_zones:
        distance = distance_calculation(lat, lon, zone["lat"], zone["lon"])
        inside = distance <= zone["radius_m"]
        was_inside = zone_state[member_name][zone["name"]]

        # if the member is now inside but was outside before, send enter alert
        if inside and not was_inside:
            send_enter_alert(member_name, zone["name"], lat, lon)

        # if the member is now outside but was inside before, send exit alert
        elif not inside and was_inside:
            send_exit_alert(member_name, zone["name"], lat, lon)

        # update the latest zone state for this member
        zone_state[member_name][zone["name"]] = inside


def build_device_id_map(token):
    """
    This function builds a dictionary from member name to ThingsBoard device ID.

    Parameters:
    token: JWT token for ThingsBoard API authentication

    Returns:
    device_ids: a dictionary that maps each member name to a device ID
    """
    device_ids = {}

    # find the device ID for each member
    for member in team_members:
        member_name = member["name"]
        device_name = member["device_name"]
        device_ids[member_name] = get_device_id(token, device_name)

    return device_ids


def main():
    token = login_ThingsBoard()
    device_ids = build_device_id_map(token)

    while True:
        try:
            # check each team member's latest location
            for member in team_members:
                member_name = member["name"]
                device_id = device_ids[member_name]

                lat, lon = get_latest_location(token, device_id)

                # if valid location is available, check whether the member enters or leaves any zone
                if lat is not None and lon is not None:
                    print(f"{member_name}: {lat}, {lon}")
                    check_member_zones(member_name, lat, lon)

                # otherwise print a message
                else:
                    print(f"{member_name}: no valid telemetry yet.")

        except Exception as e:
            print("Error:", e)

            try:
                # try to log in again if ThingsBoard connection fails
                print("Trying to re-login to ThingsBoard...")
                token = login_ThingsBoard()
                device_ids = build_device_id_map(token)
                print("Re-login successful.")

            except Exception as inner_e:
                print("Re-login failed:", inner_e)

        # wait for the next polling cycle
        time.sleep(poll_interval)


if __name__ == "__main__":
    main()