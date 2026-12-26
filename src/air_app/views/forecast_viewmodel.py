from dataclasses import dataclass, field

import pandas as pd

from air_app.models.models import STATIONS
from air_app.models.repository import PreferencesRepository
from air_app.models.services import fetch_air_quality


@dataclass
class ForecastState:
    station: str = "Copenhagen"
    parameter: str = "CO2"
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    error_message: str = ""
    is_loading: bool = False


class ForecastViewModel:
    def __init__(self) -> None:
        self.repository = PreferencesRepository()
        self.state = ForecastState(
            station=self.repository.get_station(),
            parameter=self.repository.get_parameter(),
        )

    def change_station(self, city: str) -> None:
        self.state.station = city
        self.repository.save_station(city)

    def change_parameter(self, parameter: str) -> None:
        self.state.parameter = parameter
        self.repository.save_parameter(parameter)

    def add_favorite(self, city: str) -> None:
        self.repository.add_favorite(city)

    def remove_favorite(self, city: str) -> None:
        self.repository.remove_favorite(city)

    def get_favorites(self) -> list[str]:
        return self.repository.get_favorites()

    def load_forecast(self) -> None:
        self.state.is_loading = True
        self.state.error_message = ""
        self.state.data = pd.DataFrame()

        try:
            latitude, longitude = STATIONS[self.state.station]
            self.state.data = fetch_air_quality(latitude, longitude)
        except Exception as error:
            print(repr(error))
            self.state.error_message = "Luftkvalitetsdata kunne ikke hentes."
        finally:
            self.state.is_loading = False
