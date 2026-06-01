from ninja import Router
from .services import  get_sessions_patient
from .services import get_session_detail

router= Router()

@router.get("/patient/sessions")
def patient_sessions_api(request, patient_id: int, compte_id: int): 
    return get_sessions_patient(patient_id, compte_id)
##################################
@router.get("/patient/session/{session_id}")
def patient_session_detail_api(request, session_id: int, compte_id: int):
    return get_session_detail(session_id, compte_id)
######################################
from .services import get_sessions_consultation

@router.get("/consultation/{consultation_id}/sessions")
def get_sessions_consultation_api(request, consultation_id: int, compte_id: int):
    return get_sessions_consultation(consultation_id, compte_id)


#########################creation de session par medecin############
from .schemas import CreateSessionSchema
from .services import create_session,create_examen
@router.post("/session/create")
def create_session_api(request, data: CreateSessionSchema,consultation_id):
    return create_session(request,data,consultation_id)


from .services import get_types_analyse, get_types_imagerie

@router.get("/types/analyse")
def get_types_analyse_api(request):
    return get_types_analyse()

@router.get("/types/imagerie")
def get_types_imagerie_api(request):
    return get_types_imagerie()


#####################le recuperation de session dans letablissement 
from .services import get_sessions_by_patient

@router.get("/sessions/patient/{patient_id}")
def get_sessions_by_patient_api(request, patient_id: int, type: str):
    return get_sessions_by_patient(patient_id, type)

###################### creation de sous session(reservation)##############
from .services import reserver_session
from .schemas import ReserverSessionSchema
@router.post("/sessions/{session_id}/reserver")
def reserver_session_api(request, session_id: int, data: ReserverSessionSchema):
    return reserver_session(request, session_id, data)

#################recupere les sous sessions en attente
from .services import  get_sous_sessions_en_cours
@router.get("/sous-sessions/en-cours")
def get_sous_sessions_api(request, compte_id: int):
    return get_sous_sessions_en_cours(compte_id)


#########################saisie de resultat analyse
from .services import saisir_resultats_analyse
from .schemas import SaisirResultatsSchema
@router.post("/sous-sessions/{sous_session_id}/resultats")
def saisir_resultats_api(request, sous_session_id: int, data: SaisirResultatsSchema):
    return saisir_resultats_analyse(sous_session_id, data)


##############################################
from ninja import Router, File, Form
from ninja.files import UploadedFile
from typing import List
from .services import upload_images_imagerie

@router.post("/imagerie/upload")
def upload_images_api(
    request,
    examen_id: int = Form(...),
    compte_id: int = Form(...),
    image: List[UploadedFile] = File(...) 
):
    return upload_images_imagerie(request, examen_id, image, compte_id)  

###################les interpretations
from .services import get_sessions_a_interpreter
@router.get("/biologiste/sessions")
def get_sessions_biologiste_api(request, compte_id: int):
    return get_sessions_a_interpreter(compte_id)


####
from .schemas import InterpretationSchema
from .services import saisir_interpretation

@router.post("/biologiste/sessions/{sous_session_id}/interpreter")
def saisir_interpretation_api(request, sous_session_id: int, data: InterpretationSchema):
    return saisir_interpretation(data.compte_id, sous_session_id, data.interpretation)


############# les rapports 
from .services import get_examens_a_rapporter
@router.get("/radiologue/sessions")
def get_examens_radiologue_api(request, compte_id: int):
    return get_examens_a_rapporter(compte_id)

from .schemas import SaisirRapportsSchema
from .services import saisir_rapport_imagerie

@router.post("/radiologue/sessions/{sous_session_id}/rapport")
def saisir_rapport_api(request, sous_session_id: int, data: SaisirRapportsSchema):
    return saisir_rapport_imagerie(data.compte_id, sous_session_id, data)