from dataclasses import dataclass, field

import pandas as pd

from air_app.models.models import STATIONS
from air_app.models.repository import PreferencesRepository
from air_app.models.services import fetch_air_quality


@dataclass
class HistoryState:
    station: str = "Copenhagen"
    parameter: str = "CO2"
    past_days: int = 7
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    error_message: str = ""
    is_loading: bool = False


class HistoryViewModel:
    def __init__(self) -> None:
        self.repository = PreferencesRepository()
        self.state = HistoryState(
            station=self.repository.get_station(),
            parameter=self.repository.get_parameter(),
        )

    def change_station(self, city: str) -> None:
        self.state.station = city
        self.repository.save_station(city)

    def change_parameter(self, parameter: str) -> None:
        self.state.parameter = parameter
        self.repository.save_parameter(parameter)

    def change_past_days(self, past_days: int) -> None:
        self.state.past_days = past_days

    def load_history(self) -> None:
        self.state.is_loading = True
        self.state.error_message = ""
        self.state.data = pd.DataFrame()

        try:
            latitude, longitude = STATIONS[self.state.station]
            self.state.data = fetch_air_quality(
                latitude,
                longitude,
                past_days=self.state.past_days,
            )
        except Exception as error:
            print(repr(error))
            self.state.error_message = "Historiske luftkvalitetsdata kunne ikke hentes."
        finally:
            self.state.is_loading = False
