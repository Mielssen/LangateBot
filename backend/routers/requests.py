from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import RegistrationRequest
from backend.schemas import RegistrationRequestResponse

router = APIRouter(
    prefix="/api/requests",
    tags=["Заявки"]
)


@router.get(
    "/{request_id}",
    response_model=RegistrationRequestResponse
)
def get_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    request = db.query(RegistrationRequest).filter(
        RegistrationRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Заявку не знайдено"
        )

    return request
