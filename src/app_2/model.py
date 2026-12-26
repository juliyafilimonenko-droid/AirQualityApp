import pandas as pd
import requests


AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def fetch_air_quality(latitude: float, longitude: float) -> pd.DataFrame:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ["carbon_dioxide", "european_aqi", "nitrogen_dioxide"],
        "timezone": "Europe/Copenhagen",
    }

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
    required_columns = ["time", "carbon_dioxide", "european_aqi", "nitrogen_dioxide"]
    missing_columns = [column for column in required_columns if column not in frame]
    if missing_columns:
        raise RuntimeError(
            "The air-quality API did not return the expected data: "
            + ", ".join(missing_columns)
        )

    frame = frame.rename(columns={"time": "date"})
    frame["date"] = pd.to_datetime(frame["date"])
    return frame[
        ["date", "carbon_dioxide", "european_aqi", "nitrogen_dioxide"]
    ]


if __name__ == "__main__":
    from options import STATIONS

    latitude, longitude = STATIONS["Copenhagen"]
    print(fetch_air_quality(latitude, longitude).head())
