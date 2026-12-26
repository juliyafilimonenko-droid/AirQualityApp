import plotly.express as px
import pandas as pd
from nicegui import run, ui

from air_app.models.models import PARAMETERS, STATIONS
from air_app.views.forecast_viewmodel import ForecastViewModel


def forecast_view() -> None:
    vm = ForecastViewModel()

    ui.label("Air Quality Forecast").classes("text-2xl font-bold")

    with ui.card().classes("w-full"):
        city_select = ui.select(
            options=list(STATIONS.keys()),
            value=vm.state.station,
            label="City",
        )
        parameter_select = ui.select(
            options=list(PARAMETERS.keys()),
            value=vm.state.parameter,
            label="Parameter",
        )

        spinner = ui.spinner(size="lg")
        spinner.bind_visibility_from(vm.state, "is_loading")

        @ui.refreshable
        def favorite_buttons() -> None:
            with ui.row():
                ui.button(
                    "Add current city as favorite",
                    icon="star",
                    on_click=lambda: add_favorite(),
                )
                for favorite in vm.get_favorites():
                    with ui.row():
                        ui.button(
                            favorite,
                            on_click=lambda city=favorite: select_favorite(city),
                        )
                        ui.button(
                            "Remove",
                            icon="close",
                            on_click=lambda city=favorite: remove_favorite(city),
                        )

        @ui.refreshable
        def forecast_figure() -> None:
            if vm.state.error_message:
                ui.label(vm.state.error_message).classes("text-red-600")
                return
            if vm.state.data.empty:
                ui.label("No air-quality data is available.")
                return

            column, axis_title, title = PARAMETERS[vm.state.parameter]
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
        def forecast_table() -> None:
            if vm.state.error_message:
                ui.label(vm.state.error_message).classes("text-red-600")
                return
            if vm.state.data.empty:
                ui.label("No air-quality data is available.")
                return

            table_data = vm.state.data.copy()
            table_data["date"] = pd.to_datetime(table_data["date"]).dt.strftime(
                "%d/%m %H:%M"
            )
            for column in ("carbon_dioxide", "european_aqi", "nitrogen_dioxide"):
                table_data[column] = table_data[column].astype(float).round(1)

            ui.table(
                columns=[
                    {"name": "date", "label": "Date", "field": "date"},
                    {"name": "carbon_dioxide", "label": "CO2 (ppm)", "field": "carbon_dioxide"},
                    {"name": "european_aqi", "label": "European AQI", "field": "european_aqi"},
                    {"name": "nitrogen_dioxide", "label": "NO2 (ug/m3)", "field": "nitrogen_dioxide"},
                ],
                rows=table_data.head(24).to_dict("records"),
                row_key="date",
            ).classes("w-full")

        async def update_forecast() -> None:
            vm.state.is_loading = True
            vm.state.error_message = ""
            vm.state.data = pd.DataFrame()
            forecast_figure.refresh()
            forecast_table.refresh()
            await run.io_bound(vm.load_forecast)
            forecast_figure.refresh()
            forecast_table.refresh()

        def add_favorite() -> None:
            vm.add_favorite(vm.state.station)
            favorite_buttons.refresh()

        def remove_favorite(city: str) -> None:
            vm.remove_favorite(city)
            favorite_buttons.refresh()

        async def select_favorite(city: str) -> None:
            vm.change_station(city)
            city_select.set_value(city)
            await update_forecast()

        async def change_city(event) -> None:
            vm.change_station(event.value)
            await update_forecast()

        def change_parameter(event) -> None:
            vm.change_parameter(event.value)
            forecast_figure.refresh()
            forecast_table.refresh()

        city_select.on_value_change(change_city)
        parameter_select.on_value_change(change_parameter)

        vm.load_forecast()
        favorite_buttons()
        forecast_figure()
        forecast_table()
