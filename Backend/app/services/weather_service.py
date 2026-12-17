## for app
import math
import ee

ee.Initialize(project="krishi-kalyan-cb17c")


class WeatherService:

    @staticmethod
    def get_weather(lat: float, lon: float):

        point = ee.Geometry.Point([lon, lat])

        # Latest ERA5 Land image
        era = (
            ee.ImageCollection("ECMWF/ERA5_LAND/HOURLY")
            .sort("system:time_start", False)
            .first()
        )

        sample = era.sample(point, 1000).first()

        # Temperature
        temp = sample.get("temperature_2m").getInfo()
        temp = round(temp - 273.15, 1)

        # Wind
        u = sample.get("u_component_of_wind_10m").getInfo()
        v = sample.get("v_component_of_wind_10m").getInfo()

        wind = round(math.sqrt(u*u + v*v), 1)

        return {
            "temperature": temp,
            "wind_speed": wind
        }