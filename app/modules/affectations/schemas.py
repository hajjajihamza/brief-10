from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AffectationCreate(BaseModel):
    id_gestionnaire: int
    id_client: int


class AffectationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date_affectation: datetime
    id_gestionnaire: int
    id_client: int
