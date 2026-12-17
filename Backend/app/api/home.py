from fastapi import APIRouter, HTTPException
from app.database.firebase import db

router = APIRouter(prefix="/home", tags=["Home"])


@router.get("/{user_id}")
def get_home(user_id: str):

    doc = db.collection("farms").document(user_id).get()

    if not doc.exists:
        raise HTTPException(
            status_code=404,
            detail="Farmer not found"
        )

    farm = doc.to_dict()

    return {
        "farmer": {
            "user_id": farm.get("user_id"),
            "current_crop": farm.get("current_crop"),
            "district": farm.get("district"),
            "village": farm.get("village"),
            "land_size": farm.get("land_size"),
            "season": farm.get("season"),
            "soil_type": farm.get("soil_type"),
            "water_source": farm.get("water_source"),
            "growth_stage": farm.get("growth_stage"),
        }
    }