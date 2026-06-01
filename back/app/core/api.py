from ninja import NinjaAPI
from .services import register_patient
from .schemas import RegisterSchema
from .schemas import LoginSchema
from .services import login_user
from core.models import Compte, Patient
from consultation.api import router as consul_router
from rdv.api import router as rdv
from examen.api import router as examen_router

api = NinjaAPI()


api.add_router("/consultation/",consul_router)
api.add_router("/rendezvous/",rdv)
api.add_router("/examen/",examen_router)



@api.post("/register")
def register(request, data: RegisterSchema):
    try:
        patient = register_patient(data)

        return {
            "message": "Inscription réussie",
            "patient_id": patient.id
        }

    except Exception as e:
        return {
            "error": str(e)
        }
    

@api.post("/login")
def login(request, data: LoginSchema):
    try:
        result = login_user(data)
        return {
            "message": "Login réussi",
            "data": result
        }
    except Exception as e:
        return {"error": str(e)}
    





# SCHEMA (optionnel mais propre)



#  API /me
from core.models import Compte, Patient, Medecin

@api.get("/me")
def get_me(request, compte_id: int):
    try:
        compte = Compte.objects.get(id=compte_id)
        patient = Patient.objects.get(compte=compte)

        # récupérer le medecin_id si ce compte est un médecin
        medecin_id = None
        try:
            medecin = Medecin.objects.get(compte=compte)
            medecin_id = medecin.id
        except Medecin.DoesNotExist:
            pass

        return {
            "data": {
                "compte_id": compte.id,
                "email": compte.email,
                "nom_patient": patient.nom,
                "prenom_patient": patient.prenom,
                "telephone": compte.telephone,
                "adresse": compte.adresse,
                "groupe_sanguin": patient.groupe_sanguin,
                "medecin_id": medecin_id,  # ← ajout
            }
        }

    except Compte.DoesNotExist:
        return {"error": "Compte introuvable"}
    except Patient.DoesNotExist:
        return {"error": "Patient introuvable"}










