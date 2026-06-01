from ninja import Schema
from typing import Optional

class CreateExamenSchema(Schema):
    type_id: int
    partie_corps: Optional[str] = None

class CreateSessionSchema(Schema):
    type: str
    examens: list[CreateExamenSchema]


class ReserverSessionSchema(Schema):
    examen_ids: list[int]
    labo_id: int


class ResultatExamenSchema(Schema):
    examen_id: int
    valeur: str

class SaisirResultatsSchema(Schema):
    resultats: list[ResultatExamenSchema]


class InterpretationSchema(Schema):
    compte_id: int
    interpretation: str


class RapportExamenSchema(Schema):
    examen_id: int
    valeur: str

class SaisirRapportsSchema(Schema):
    compte_id: int
    rapports: list[RapportExamenSchema]

