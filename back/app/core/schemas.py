# app/core/schemas.py

from ninja import Schema
from typing import Optional

class RegisterSchema(Schema):
    email: str
    password: str

    telephone: str
    adresse: str

    nom_patient: str
    prenom_patient: str
    date_naissance: str
    lieu_naissance: str
    sexe: str

    nin: Optional[str] = None
    groupe_sanguin: Optional[str] = None


class LoginSchema(Schema):
    email: str
    password: str



class PatientOut(Schema):
    compte_id: int
    email: str
    nom_patient: str
    prenom_patient: str
    telephone: str
    adresse: str
    groupe_sanguin: str



class ConsultationSchema(Schema):
    id: int
    date: str
    medecin: str
    etablissement: str


class CreateRendezVousSchema(Schema):
    patient_id: int
    medecin_id: int
    etablissement_id: int

    date: str
    heure: str

class DisponibiliteSchema(Schema):
    medecin_id: int
    date: str