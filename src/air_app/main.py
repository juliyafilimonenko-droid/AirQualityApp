from nicegui import ui

from air_app.views.forecast import forecast_view
from air_app.views.history import history_view


def root() -> None:
    with ui.header():
        ui.label("Air Quality App")
    with ui.left_drawer():
        ui.link("Forecast", "/")
        ui.link("History", "/history")

    ui.query(".nicegui-content").classes("w-full")
    ui.sub_pages({
        "/": forecast_view,
        "/history": history_view,
    }).classes("w-full")


if __name__ == "__main__":
    ui.run(root, reload=False, storage_secret="air-app-local-storage-secret")
