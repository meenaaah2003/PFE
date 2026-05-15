from .models import Compte, Patient
from core.models import Medecin, Etablissement, RendezVous
from django.contrib.auth.hashers import make_password
from django.db.models import Q
def register_patient(data):

    # 1. créer compte
    compte = Compte.objects.create(
        email=data.email,
        password= make_password(data.password), 
        telephone=data.telephone,
        adresse=data.adresse
    )

    # 2. créer patient
    patient = Patient.objects.create(
        nom=data.nom_patient,
        prenom=data.prenom_patient,
        date_naissance=data.date_naissance,
        lieu_naissance=data.lieu_naissance,
        nin=data.nin,
        sexe=data.sexe,
        groupe_sanguin=data.groupe_sanguin,
        compte=compte,
        gestionnaire=compte 
    )

    return patient

from django.contrib.auth.hashers import check_password
from .models import Compte

def login_user(data):

    try:
        compte = Compte.objects.get(email=data.email)
    except Compte.DoesNotExist:
        raise Exception("Compte introuvable")

    if not check_password(data.password, compte.password):
        raise Exception("Mot de passe incorrect")

    #  patient propriétaire
    patient = compte.proprietaire

    return {
        "compte_id": compte.id,
        "patient_id": patient.id,
        "nom": patient.nom,
        "prenom": patient.prenom
    }





from .models import Consultation, Compte, Patient
from core.models import MedecinEtablissement

def get_patient_consultations(compte_id, patient_id):

    compte = Compte.objects.get(id=compte_id)

    patient = Patient.objects.get(id=patient_id)

    # sécurité
    if patient.compte != compte and patient.gestionnaire != compte:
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



def get_consultation_detail(consultation_id, compte_id):

    compte = Compte.objects.get(id=compte_id)

    consultation = Consultation.objects.select_related(
        'patient',
        'medecin',
        'medecin__compte',
        'medecin__compte__proprietaire'
    ).get(id=consultation_id)

    patient = consultation.patient

    # sécurité
    if patient.compte != compte and patient.gestionnaire != compte:
        raise Exception("Accès refusé")

    medecin_etab = MedecinEtablissement.objects.filter(
        medecin=consultation.medecin,
        statut='valide'
    ).first()

    etablissement_nom = (
        medecin_etab.etablissement.nom
        if medecin_etab else "Non défini"
    )

    return {
        "id": consultation.id,
        "date": consultation.date.strftime("%d/%m/%Y %H:%M"),

        "medecin":
            f"Dr. "
            f"{consultation.medecin.compte.proprietaire.nom} "
            f"{consultation.medecin.compte.proprietaire.prenom}",

        "patient":
            f"{patient.nom} {patient.prenom}",

        "etablissement": etablissement_nom,

        "symptomes": consultation.symptomes,
        "diagnostic": consultation.diagnostic,
        "prescription": consultation.prescription,
        "recommandations": consultation.recommandations,

        # remarque cachée si besoin
        "remarque":
            consultation.remarque
            if consultation.visibilite != "patient"
            else None
    }


def create_rendezvous(data, compte_id):

    compte = Compte.objects.get(id=compte_id)

    patient = Patient.objects.get(id=data.patient_id)

    # sécurité
    if patient.compte != compte and patient.gestionnaire != compte:
        raise Exception("Accès refusé")

    medecin = Medecin.objects.get(id=data.medecin_id)

    etablissement = Etablissement.objects.get(
        id=data.etablissement_id
    )

    rdv = RendezVous.objects.create(
        patient=patient,
        medecin=medecin,
        etablissement=etablissement,
        date=data.date,
        heure=data.heure,
        statut='prevu'
    )

    return {
        "message": "Rendez-vous créé",
        "rdv_id": rdv.id
    }


def get_medecin_disponibilites(data):

    all_slots = [
        "08:00",
        "09:00",
        "10:00",
        "11:00",
        "14:00",
        "15:00",
        "16:00",
    ]

    rdvs = RendezVous.objects.filter(
        medecin_id=data.medecin_id,
        date=data.date,
        statut='prevu'
    )

    booked_slots = []

    for rdv in rdvs:
        booked_slots.append(
            rdv.heure.strftime("%H:%M")
        )

    available_slots = []

    for slot in all_slots:

        if slot not in booked_slots:
            available_slots.append(slot)

    return available_slots


def search_medecins(query):

    medecins = Medecin.objects.filter(
        Q(compte__proprietaire__nom__icontains=query) |
        Q(compte__proprietaire__prenom__icontains=query)
    )

    results = []

    for m in medecins:

        results.append({
            "id": m.id,
            "nom": f"Dr. {m.compte.proprietaire.nom} {m.compte.proprietaire.prenom}"
        })

    return results

def search_etablissements(query):

    etablissements = Etablissement.objects.filter(
        nom__icontains=query
    )

    results = []

    for e in etablissements:

        results.append({
            "id": e.id,
            "nom": e.nom
        })

    return results