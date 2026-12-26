import plotly.express as px
import pandas as pd
from nicegui import ui
from nicegui import run

from options import PARAMETERS, STATIONS
from viewmodel import AirQualityViewModel


def parameter_settings(parameter: str) -> tuple[str, str]:
    if parameter == "CO₂":
        return "CO₂ forecast", "CO₂ (ppm)"
    if parameter == "AQI":
        return "European AQI forecast", "European AQI"
    return "NO₂ forecast", "NO₂ (μg/m³)"


def air_quality_view() -> None:
    vm = AirQualityViewModel()

    ui.label("Air Quality App").classes("text-2xl font-bold")
    ui.label("Open-Meteo air-quality data").classes("text-gray-500")

    with ui.card().classes("w-full"):
        city_select = ui.select(
            options=list(STATIONS.keys()),
            value=vm.state.station,
            label="City",
        )
        city_select.bind_value_to(vm.state, "station")

        parameter_select = ui.select(
            options=list(PARAMETERS.keys()),
            value=vm.state.parameter,
            label="Parameter",
        )
        parameter_select.bind_value_to(vm.state, "parameter")

        async def change_city(event) -> None:
            vm.change_station(event.value)
            await refresh_air_quality()

        def change_parameter(event) -> None:
            vm.change_parameter(event.value)
            air_quality_figure.refresh()
            air_quality_table.refresh()

        city_select.on_value_change(change_city)
        parameter_select.on_value_change(change_parameter)

        @ui.refreshable
        def loading_spinner() -> None:
            if vm.state.is_loading:
                ui.spinner(size="lg")

        @ui.refreshable
        def air_quality_figure() -> None:
            if vm.state.error_message:
                ui.label(vm.state.error_message).classes("text-red-600")
                return
            elif vm.state.data.empty:
                ui.label("No air-quality data is available.").classes("text-gray-500")
                return

            title, axis_title = parameter_settings(vm.state.parameter)
            column = vm.parameter_column()
            fig = px.line(
                vm.state.data,
                x="date",
                y=column,
                markers=True,
                title=title,
                labels={column: axis_title},
            ).update_layout(yaxis_title=axis_title)
            ui.plotly(fig).classes("w-full")

        @ui.refreshable
        def air_quality_table() -> None:
            if vm.state.error_message:
                ui.label(vm.state.error_message).classes("text-red-600")
                return
            if vm.state.data.empty:
                ui.label("No air-quality data is available.").classes("text-gray-500")
                return

            table_data = vm.state.data.copy()
            table_data["date"] = pd.to_datetime(table_data["date"]).dt.strftime(
                "%d/%m %H:%M"
            )
            for column in (
                "carbon_dioxide",
                "european_aqi",
                "nitrogen_dioxide",
            ):
                table_data[column] = table_data[column].astype(float).round(1)

            columns = [
                {"name": "date", "label": "Date", "field": "date", "align": "left"},
                {
                    "name": "carbon_dioxide",
                    "label": "CO₂ (ppm)",
                    "field": "carbon_dioxide",
                },
                {
                    "name": "european_aqi",
                    "label": "European AQI",
                    "field": "european_aqi",
                },
                {
                    "name": "nitrogen_dioxide",
                    "label": "NO₂ (μg/m³)",
                    "field": "nitrogen_dioxide",
                },
            ]
            ui.table(
                columns=columns,
                rows=table_data.head(24).to_dict("records"),
                row_key="date",
            ).classes("w-full")

        async def refresh_air_quality() -> None:
            vm.state.is_loading = True
            vm.state.error_message = ""
            vm.state.data = pd.DataFrame()
            loading_spinner.refresh()
            air_quality_figure.refresh()
            air_quality_table.refresh()
            await run.io_bound(vm.load_air_quality)
            loading_spinner.refresh()
            air_quality_figure.refresh()
            air_quality_table.refresh()

        vm.load_air_quality()
        loading_spinner()
        air_quality_figure()
        air_quality_table()


air_quality_view()
ui.run()
