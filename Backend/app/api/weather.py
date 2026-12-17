from fastapi import APIRouter

from app.services.weather.service import weather_service

router = APIRouter(
    prefix="/weather",
    tags=["Weather"],
)


@router.get("/")
def get_weather(
    district: str,
    lat: float,
    lon: float,
):
    return weather_service.get_current_weather(
        district=district,
        latitude=lat,
        longitude=lon,
    )