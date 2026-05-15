from ninja import NinjaAPI
from .services import register_patient
from .services import register_patient
from .schemas import RegisterSchema
from .schemas import LoginSchema
from .services import login_user
from core.models import Compte, Patient
from .models import Consultation, Compte
from .schemas import ConsultationSchema
from .services import get_patient_consultations
from core.services import get_consultation_detail
from core.schemas import CreateRendezVousSchema
from core.services import create_rendezvous
from core.schemas import DisponibiliteSchema
from core.services import get_medecin_disponibilites
from .services import search_medecins
from .services import search_etablissements
api = NinjaAPI()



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
@api.get("/me")
def get_me(request, compte_id: int):
    try:
        compte = Compte.objects.get(id=compte_id)
        patient = Patient.objects.get(compte=compte)

        return {
            "data": {
                "compte_id": compte.id,
                "email": compte.email,
                "nom_patient": patient.nom,
                "prenom_patient": patient.prenom,
                "telephone": compte.telephone,
                "adresse": compte.adresse,
                "groupe_sanguin": patient.groupe_sanguin,
            }
        }

    except Compte.DoesNotExist:
        return {"error": "Compte introuvable"}

    except Patient.DoesNotExist:
        return {"error": "Patient introuvable"}
    

@api.get("/consultations", response=list[ConsultationSchema])
def consultations(request, compte_id: int, patient_id: int):

    return get_patient_consultations(
        compte_id,
        patient_id
    )    



@api.get("/consultation/{consultation_id}")
def consultation_detail(
    request,
    consultation_id: int,
    compte_id: int
):
    return get_consultation_detail(
        consultation_id,
        compte_id
    )




@api.post("/rendezvous/create")
def create_rendezvous_api(
    request,
    data: CreateRendezVousSchema,
    compte_id: int
):
    return create_rendezvous(
        data,
        compte_id
    )


@api.post("/medecin/disponibilites")
def medecin_disponibilites(
    request,
    data: DisponibiliteSchema
):
    return get_medecin_disponibilites(data)

@api.get("/medecins/search")
def search_medecins_api(request, q: str):

    return search_medecins(q)

@api.get("/etablissements/search")
def search_etablissements_api(request, q: str):

    return search_etablissements(q)


