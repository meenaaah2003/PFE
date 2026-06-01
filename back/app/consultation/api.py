from ninja import Router
from .schemas import ConsultationSchema
from core.models import Consultation, Compte,Patient
from core.models import Medecin, Etablissement
from .services import get_patient_consultations
from .services import get_consultation_detail
router = Router()

@router.get("/consultations", response=list[ConsultationSchema])
def consultations(request, compte_id: int, patient_id: int):

    return get_patient_consultations(
        compte_id,
        patient_id
    )    



######detail dune consultation
@router.get("/consultationdetail/{consultation_id}")
def consultation_detail(
    request,
    consultation_id: int,
    compte_id: int
):
    return get_consultation_detail(
        consultation_id,
        compte_id
    )

########################################

from .services import get_medecin_patients

@router.get("/medecin/patients")
def medecin_patients(request, compte_id: int, search: str = ""):
    return get_medecin_patients(compte_id, search or None)


###########################
from .services import get_patient_infos

@router.get("/medecin/patient/{patient_id}/infos")
def patient_infos(request, patient_id: int, compte_id: int):
    return get_patient_infos(patient_id, compte_id)


################
from .schemas import ConsultationCreateSchema
from .services import create_consultation
@router.post("/create")
def consultationcreate_api(request,data:ConsultationCreateSchema):
    result = create_consultation(request,data)
    return {"success": True,"id": result["consultation_id"]}

################################

from .schemas import GetRdvSchema
from .services import get_rdv_patient_medecin
from ninja import Query
@router.get("/rdv/patient/medecin")
def get_rdv_patient_medecin_api(request, data:GetRdvSchema= Query(...)):
    rdv = get_rdv_patient_medecin(request,data)
    if rdv is None:
        return{"rdv" : None}
    return {"rdv" : rdv}    