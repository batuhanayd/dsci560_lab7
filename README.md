# DSCI 560 – Lab 7: Mobile Phone–based IoT with ThingsBoard

Custom mapping solution for **Lab Assignment 7**: phone GPS data is sent to ThingsBoard (IoT Hub on AWS), and this repo adds a **team safety monitoring** system that alerts when members enter or leave LA high-risk zones derived from public crime data.

## What This Repo Does

- **High-risk zones**: Uses LA City open crime data to find crime hotspots and define circular zones.
- **Zone names**: Geocodes zone centers to get readable place names (e.g. neighborhood names).
- **Alerts**: A script polls ThingsBoard for each team member’s latest location, checks if they are inside any high-risk zone, and sends email alerts to other team members on enter/exit.

## File Structure

```
dsci560_lab7/
├── README.md
├── high_rask_zones.py   # Fetches LA crime data, grids it, and outputs top-N hotspot zones
├── rename_for_zones.py  # Geocodes zone (lat, lon) to human-readable names (e.g. neighborhood)
└── risk_alert.py        # Polls ThingsBoard for device locations; emails team on zone enter/exit
```

## Prerequisites

- **ThingsBoard** on an EC2 instance (Owntracks apps sending HTTP telemetry to ThingsBoard).
- **Python 3** with: `pandas`, `requests`, `geopy` (for `rename_for_zones.py`).
- **Environment variables** for `risk_alert.py`: `SENDER_EMAIL`, `SENDER_PASSWORD` (see below).

## Gmail & Environment Variables

`risk_alert.py` sends email alerts using SMTP. For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833), not your normal account password.

Set these environment variables **before** running `risk_alert.py`:

### Windows (PowerShell)

For the current terminal session:

```powershell
$env:SENDER_EMAIL = "your-email@gmail.com"
$env:SENDER_PASSWORD = "your-app-password"

python risk_alert.py
```

To set them permanently (User-level):

```powershell
[System.Environment]::SetEnvironmentVariable("SENDER_EMAIL", "your-email@gmail.com", "User")
[System.Environment]::SetEnvironmentVariable("SENDER_PASSWORD", "your-app-password", "User")
```

Restart your terminal/IDE after setting them permanently.

### Mac / Linux (Bash)

```bash
export SENDER_EMAIL="your-email@gmail.com"
export SENDER_PASSWORD="your-app-password"

python risk_alert.py
```

(No spaces around `=`.)

## Quick Usage

1. **Generate high-risk zones** (optional; you can also maintain the list by hand):
   ```bash
   python high_rask_zones.py
   ```
   Copy the printed list into `rename_for_zones.py` or `risk_alert.py` as needed.

2. **Get readable zone names** (optional):
   ```bash
   python rename_for_zones.py
   ```
   Paste the updated `high_risk_zones` into `risk_alert.py`.

3. **Run the safety monitor** (after setting `SENDER_EMAIL` and `SENDER_PASSWORD`):
   ```bash
   python risk_alert.py
   ```
   Edit `tb_url`, `team_members`, and `high_risk_zones` in `risk_alert.py` to match your ThingsBoard and devices.

## Assignment Context

This fulfills the **custom mapping solution** (Section 6) of the lab: multiple phones send data to an IoT hub (ThingsBoard on AWS); this code uses GPS (and optionally other Owntracks data) to build a multi-phone safety application with zone-based alerts.

