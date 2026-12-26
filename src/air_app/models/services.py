import pandas as pd
import requests


AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def fetch_air_quality(
    latitude: float,
    longitude: float,
    past_days: int = 0,
) -> pd.DataFrame:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ["carbon_dioxide", "european_aqi", "nitrogen_dioxide"],
        "timezone": "Europe/Copenhagen",
    }
    if past_days:
        params["past_days"] = past_days

    try:
        response = requests.get(AIR_QUALITY_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.Timeout as error:
        raise RuntimeError("The air-quality request timed out.") from error
    except requests.ConnectionError as error:
        raise RuntimeError("Could not connect to the air-quality API.") from error
    except requests.HTTPError as error:
        raise RuntimeError(
            f"The air-quality API returned HTTP {response.status_code}."
        ) from error

    data = response.json()
    hourly = data.get("hourly")
    if not hourly:
        raise RuntimeError("The air-quality API did not return hourly data.")

    frame = pd.DataFrame(hourly)
    required = ["time", "carbon_dioxide", "european_aqi", "nitrogen_dioxide"]
    missing = [column for column in required if column not in frame]
    if missing:
        raise RuntimeError(
            "The air-quality API did not return: " + ", ".join(missing)
        )

    frame = frame.rename(columns={"time": "date"})
    frame["date"] = pd.to_datetime(frame["date"])
    return frame[["date", "carbon_dioxide", "european_aqi", "nitrogen_dioxide"]]
