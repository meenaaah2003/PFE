from core.models import Consultation, Compte, Patient,RendezVous
from core.models import MedecinEtablissement



#######liste de consultation
def get_patient_consultations(compte_id, patient_id):

    compte = Compte.objects.get(id=compte_id)

    patient = Patient.objects.get(id=patient_id)

    # accepte le proprio, le gestionnaire OU un médecin
    est_proprio = patient.compte == compte
    est_gestionnaire = patient.gestionnaire == compte
    est_medecin = hasattr(compte, 'medecin')
    

    if not (est_proprio or est_gestionnaire or est_medecin):
        raise Exception("Accès refusé")

    consultations = Consultation.objects.filter(
        patient=patient
    ).select_related(
    'medecin',
    'medecin__compte',
    'medecin__compte__proprietaire'
    )

    result = []

    for c in consultations:

        medecin_etab = MedecinEtablissement.objects.filter(
            medecin=c.medecin,
            statut='valide'
        ).first()

        etablissement_nom = (
            medecin_etab.etablissement.nom
            if medecin_etab else "Non défini"
        )

        result.append({
            "id": c.id,
            "date": c.date.strftime("%d/%m/%Y %H:%M"),
            "medecin": f"Dr. {c.medecin.compte.proprietaire.nom} {c.medecin.compte.proprietaire.prenom}",
            "etablissement": etablissement_nom
        })

    return result

###details de consultation
def get_consultation_detail(consultation_id, compte_id):

    compte = Compte.objects.get(id=compte_id)

    consultation = Consultation.objects.select_related(
        'patient',
        'medecin',
        'medecin__compte',
        'medecin__compte__proprietaire'
    ).get(id=consultation_id)

    patient = consultation.patient

    est_proprio = patient.compte == compte
    est_gestionnaire = patient.gestionnaire == compte
    est_medecin_autorise = (
        hasattr(compte, 'medecin') and (
            compte.medecin == consultation.medecin
            or consultation.visibilite in ['publique', 'medecins']  # ← tous les médecins
        )
    )

    if not (est_proprio or est_gestionnaire or est_medecin_autorise):
        raise Exception("Accès refusé")

    medecin_etab = MedecinEtablissement.objects.filter(
        medecin=consultation.medecin,
        statut='valide'
    ).first()

    etablissement_nom = (
        medecin_etab.etablissement.nom
        if medecin_etab else "Non défini"
    )

    cacher_diagnostic = (
        consultation.visibilite == 'medecins' and 
        (est_proprio or est_gestionnaire) and 
        not est_medecin_autorise
    )

    return {
        "id": consultation.id,
        "date": consultation.date.strftime("%d/%m/%Y %H:%M"),
        "medecin": f"Dr. {consultation.medecin.compte.proprietaire.nom} {consultation.medecin.compte.proprietaire.prenom}",
        "patient": f"{patient.nom} {patient.prenom}",
        "etablissement": etablissement_nom,
        "symptomes": consultation.symptomes,
        "diagnostic": None if cacher_diagnostic else consultation.diagnostic,
        "prescription": consultation.prescription,
        "recommandations": consultation.recommandations,
        "visibilite": consultation.visibilite,
        "cacher_resultats": cacher_diagnostic,
    }

# ── Recherche dans TOUS les patients du système
def get_medecin_patients(compte_id, search=None):
    compte = Compte.objects.get(id=compte_id)
    

    patients = Patient.objects.all()

    if search:
        patients = patients.filter(
            nom__icontains=search
        ) | patients.filter(
            prenom__icontains=search
        )

    return [
        {
            "id": p.id,
            "nom": p.nom,
            "prenom": p.prenom,
            "date_naissance": p.date_naissance.strftime("%d/%m/%Y"),
        }
        for p in patients
    ]

# ── Infos personnelles — accessible à tout médecin
def get_patient_infos(patient_id, compte_id):
    compte = Compte.objects.get(id=compte_id)
    medecin = compte.medecin  # vérifier que c'est un médecin

    patient = Patient.objects.get(id=patient_id)

    return {
        "id": patient.id,
        "nom": patient.nom,
        "prenom": patient.prenom,
        "date_naissance": patient.date_naissance.strftime("%d/%m/%Y"),
        "sexe": patient.get_sexe_display(),
        "groupe_sanguin": patient.groupe_sanguin or "Non renseigné",
        "lieu_naissance": patient.lieu_naissance,
        "nin": patient.nin,
    }

# ── Consultations — tout médecin peut voir, filtre mes_consultations disponible
def get_patient_consultations_medecin(compte_id, patient_id, mes_consultations=False):
    compte = Compte.objects.get(id=compte_id)
    medecin = compte.medecin
    patient = Patient.objects.get(id=patient_id)

    consultations = Consultation.objects.filter(
        patient=patient
    ).select_related(
        'medecin',
        'medecin__compte',
        'medecin__compte__proprietaire'
    )

    if mes_consultations:
        consultations = consultations.filter(medecin=medecin)

    result = []
    for c in consultations:
        medecin_etab = MedecinEtablissement.objects.filter(
            medecin=c.medecin,
            statut='valide'
        ).first()

        etablissement_nom = (
            medecin_etab.etablissement.nom
            if medecin_etab else "Non défini"
        )

        result.append({
            "id": c.id,
            "date": c.date.strftime("%d/%m/%Y %H:%M"),
            "medecin": f"Dr. {c.medecin.compte.proprietaire.nom} {c.medecin.compte.proprietaire.prenom}",
            "etablissement": etablissement_nom,
        })

    return result


####################
from datetime import datetime 
from rdv.services import assurer_rdv
def create_consultation(request,data):
    if data.rdv_id:
        assurer_rdv(data.rdv_id, data.medecin_id)
    consultation= Consultation.objects.create(
        medecin_id = data.medecin_id,
        patient_id = data.patient_id,
        date = datetime.now(),
        symptomes = data.symptomes,
        diagnostic = data.diagnostic,
        recommandations = data.recommandations,
        visibilite = data.visibilite,
        prescription = data.prescription,
    )
    return {
    "message": "Consultation créée",
    "consultation_id": consultation.id
}

#####################
from datetime import date
def get_rdv_patient_medecin(request,data):
    
    medecin_id= data.medecin_id
    patient_id = data.patient_id
    try:
        rdv = RendezVous.objects.get(
            medecin = medecin_id,
            patient = patient_id,
            date = date.today(),
            statut = 'prevu'
        )
        return {
            "id": rdv.id,
            "patient" : str(rdv.patient),
            "date":str(rdv.date),
            "heure":str(rdv.heure)
        }
    except RendezVous.DoesNotExist:
        return None