from .schemas import CreateRendezVousSchema
from .services import create_rendezvous
from .schemas import DisponibiliteSchema
from .services import get_medecin_disponibilites
from .services import search_medecins
from .services import search_etablissements
from .services import get_specialites
from .services import get_patient_rendezvous

from ninja import Router

router = Router()

##########creation de rdv
@router.post("/create")
def create_rendezvous_api(
    request,
    data: CreateRendezVousSchema,
    compte_id: int
):
    return create_rendezvous(
        data,
        compte_id
    )

################verifier les diponibilite 
@router.post("/medecin/disponibilites")
def medecin_disponibilites(
    request,
    data: DisponibiliteSchema
):
    return get_medecin_disponibilites(data)

############recherche de medecin
@router.get("/medecins/search")
def search_medecins_api(
    request,
    q: str = None,
    specialite: str = None
 ):
    return search_medecins(
        query=q,
        specialite=specialite
    )

#################recherche detablissement 
@router.get("/etablissements/search")
def search_etablissements_api(
    request,
    q: str = None,
    ville: str = None,
    type_etab: str = None  
):
    return search_etablissements(
        query=q,
        ville=ville,
        type_etab=type_etab  
    )

######################

@router.get("/specialites")
def get_specialites_api(request):
    return get_specialites()

#############################
@router.get("/patient/rdv")
def get_patient_rendezvous_api(request, compte_id: int, patient_id: int = None, medecin_id: int = None):
    return get_patient_rendezvous(compte_id, patient_id,medecin_id)

######################
from .services import modifier_rendezvous
from .schemas import ModifierRendezVousSchema

@router.put("/modifier")
def modifier_rendezvous_api(request, data: ModifierRendezVousSchema, compte_id: int):
    return modifier_rendezvous(
        rdv_id=data.rdv_id,
        compte_id=compte_id,
        nouvelle_date=data.nouvelle_date,
        nouvelle_heure=data.nouvelle_heure
    )


########################
from .services import annuler_rendezvous

@router.put("/annuler")
def annuler_rendezvous_api(request, rdv_id: int, compte_id: int):
    return annuler_rendezvous(rdv_id, compte_id)



#############################
from .services import get_medecins_du_patient

@router.get("/patient/medecins")
def get_medecins_du_patient_api(request, patient_id: int, compte_id: int):
    return get_medecins_du_patient(patient_id, compte_id)