import pandas as pd
import plotly.express as px
import sys
from pathlib import Path
from nicegui import ui

src_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(src_dir))

from app_2.model import fetch_air_quality
from app_2.options import STATIONS


# def make_co2_table() -> pd.DataFrame:
#     return pd.DataFrame(
#         {
#             "time": ["08:00", "10:00", "12:00", "14:00", "16:00"],
#             "carbon_dioxide": [421.2, 422.5, 424.1, 423.6, 422.8],
#             "european_aqi": [37, 41, 45, 43, 38],
#         }
#     )

try:
    co2_data = fetch_air_quality(*STATIONS["Copenhagen"])
except Exception as error:
    co2_data = pd.DataFrame(
        {
            "date": [],
            "carbon_dioxide": [],
            "european_aqi": [],
            "nitrogen_dioxide": [],
        }
    )
    print(repr(error))
selected_parameter = "carbon_dioxide"


def make_co2_plot(df: pd.DataFrame, parameter: str = "carbon_dioxide"):
    if parameter == "carbon_dioxide":
        title = "CO₂ forecast"
        y_title = "CO₂ (ppm)"
    else:
        title = "AQI forecast"
        y_title = "European AQI"

    return px.line(
        df,
        x="date",
        y=parameter,
        markers=True,
        title=title,
        labels={parameter: y_title},
    ).update_layout(yaxis_title=y_title)


def update_plot() -> None:
    plot.figure = make_co2_plot(co2_data, selected_parameter)
    plot.update()
    ui.notify("CO₂ forecast updated")


def select_parameter(parameter: str) -> None:
    global selected_parameter
    selected_parameter = parameter
    update_plot()


ui.label("CO₂ Forecast App").classes("text-2xl font-bold")
ui.label("Model data for Copenhagen").classes("text-gray-500")

with ui.card().classes("w-full"):
    with ui.row():
        ui.button("CO₂", on_click=lambda: select_parameter("carbon_dioxide"))
        ui.button("AQI", on_click=lambda: select_parameter("european_aqi"))

    plot = ui.plotly(make_co2_plot(co2_data)).classes("w-full")

ui.run()
