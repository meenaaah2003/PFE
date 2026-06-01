from ninja import Schema
from typing import Optional

class ConsultationSchema(Schema):
    id: int
    date: str
    medecin: str
    etablissement: str


class PatientInfoSchema(Schema):
    id: int
    nom: str
    prenom: str
    date_naissance: str
    sexe: str
    groupe_sanguin: str
    lieu_naissance: str
    nin: Optional[str] = None

class PatientSearchSchema(Schema):
    id: int
    nom: str
    prenom: str
    date_naissance: str


class ConsultationCreateSchema(Schema):
    rdv_id: Optional[int] = None 
    medecin_id:int
    patient_id:int
    symptomes:str
    diagnostic:str 
    recommandations:Optional[str]=None
    visibilite: Optional[str]=None
    prescription:Optional[str]=None


class GetRdvSchema(Schema):
    medecin_id:int
    patient_id:int
    


