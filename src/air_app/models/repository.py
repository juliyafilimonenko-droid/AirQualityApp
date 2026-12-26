from nicegui import app


class PreferencesRepository:
    STATION_KEY = "selected_station"
    PARAMETER_KEY = "selected_parameter"
    FAVORITES_KEY = "favorite_cities"

    def get_station(self, default: str = "Copenhagen") -> str:
        return str(app.storage.user.get(self.STATION_KEY, default))

    def get_parameter(self, default: str = "CO2") -> str:
        return str(app.storage.user.get(self.PARAMETER_KEY, default))

    def save_station(self, city: str) -> None:
        app.storage.user[self.STATION_KEY] = city

    def save_parameter(self, parameter: str) -> None:
        app.storage.user[self.PARAMETER_KEY] = parameter

    def get_favorites(self) -> list[str]:
        favorites = app.storage.user.get(self.FAVORITES_KEY, [])
        return list(favorites) if isinstance(favorites, list) else []

    def add_favorite(self, city: str) -> None:
        favorites = self.get_favorites()
        if city not in favorites:
            favorites.append(city)
            app.storage.user[self.FAVORITES_KEY] = favorites

    def remove_favorite(self, city: str) -> None:
        favorites = self.get_favorites()
        if city in favorites:
            favorites.remove(city)
            app.storage.user[self.FAVORITES_KEY] = favorites
