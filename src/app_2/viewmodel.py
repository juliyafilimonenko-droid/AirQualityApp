from dataclasses import dataclass, field

import pandas as pd

from model import fetch_air_quality
from options import PARAMETERS, STATIONS


@dataclass
class AirQualityState:
    station: str = "Copenhagen"
    parameter: str = "CO₂"
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    error_message: str = ""
    is_loading: bool = False


class AirQualityViewModel:
    def __init__(self) -> None:
        self.state = AirQualityState()

    def change_station(self, city: str) -> None:
        self.state.station = city
        print(f"State changed: station={self.state.station}")

    def change_parameter(self, parameter: str) -> None:
        self.state.parameter = parameter
        print(
            f"State changed: station={self.state.station}, "
            f"parameter={self.parameter_column()}"
        )

    def load_air_quality(self) -> None:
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

    def parameter_column(self) -> str:
        return PARAMETERS[self.state.parameter]
