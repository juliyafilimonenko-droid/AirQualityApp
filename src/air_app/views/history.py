import plotly.express as px
import pandas as pd
from nicegui import run, ui

from air_app.models.models import PARAMETERS, STATIONS
from air_app.views.history_viewmodel import HistoryViewModel


def history_view() -> None:
    vm = HistoryViewModel()

    ui.label("Air Quality History").classes("text-2xl font-bold")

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
        days_select = ui.select(
            options=[1, 7, 30, 92],
            value=vm.state.past_days,
            label="Days back",
        )

        spinner = ui.spinner(size="lg")
        spinner.bind_visibility_from(vm.state, "is_loading")

        @ui.refreshable
        def history_figure() -> None:
            if vm.state.error_message:
                ui.label(vm.state.error_message).classes("text-red-600")
                return
            if vm.state.data.empty:
                ui.label("No historical air-quality data is available.")
                return

            column, axis_title, title = PARAMETERS[vm.state.parameter]
            fig = px.line(
                vm.state.data,
                x="date",
                y=column,
                markers=True,
                title=f"{title} - last {vm.state.past_days} days",
                labels={column: axis_title},
            ).update_layout(yaxis_title=axis_title)
            ui.plotly(fig).classes("w-full")

        async def reload_history() -> None:
            vm.state.is_loading = True
            vm.state.error_message = ""
            vm.state.data = pd.DataFrame()
            history_figure.refresh()
            await run.io_bound(vm.load_history)
            history_figure.refresh()

        async def change_city(event) -> None:
            vm.change_station(event.value)
            await reload_history()

        def change_parameter(event) -> None:
            vm.change_parameter(event.value)
            history_figure.refresh()

        async def change_days(event) -> None:
            vm.change_past_days(event.value)
            await reload_history()

        city_select.on_value_change(change_city)
        parameter_select.on_value_change(change_parameter)
        days_select.on_value_change(change_days)

        vm.load_history()
        history_figure()
