from ninja import Schema
from typing import Optional
from datetime import date


class CreateRendezVousSchema(Schema):
    patient_id: int
    medecin_id: int
    etablissement_id: int

    date: date      
    heure: str

class DisponibiliteSchema(Schema):
    medecin_id: int
    date: date   


class ModifierRendezVousSchema(Schema):
    rdv_id: int
    nouvelle_date: date
    nouvelle_heure: str