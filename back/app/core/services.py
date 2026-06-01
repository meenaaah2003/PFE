from .models import Compte, Patient
from django.contrib.auth.hashers import make_password
from django.db.models import Q

from django.contrib.auth.hashers import check_password



####creation de compte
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

###login####################

def login_user(data):
    try:
        compte = Compte.objects.get(email=data.email)
    except Compte.DoesNotExist:
        raise Exception("Compte introuvable")

    if not check_password(data.password, compte.password):
        raise Exception("Mot de passe incorrect")

    proprietaire = compte.proprietaire
    roles = [r.nom for r in compte.roles.all()]

    # infos assistant
    etablissement_type = None
    etablissement_nom = None
    etablissement_id = None
    if hasattr(compte, 'assistant'):
        etablissement_type = compte.assistant.etablissement.type
        etablissement_nom = compte.assistant.etablissement.nom
        etablissement_id = compte.assistant.etablissement.id

    # infos biologiste
    est_biologiste = "biologiste" in roles
    etablissement_biologiste_type = None
    etablissement_biologiste_nom = None
    etablissement_biologiste_id = None
    if hasattr(compte, 'biologiste'):
        etablissement_biologiste_type = compte.biologiste.etablissement.type
        etablissement_biologiste_nom = compte.biologiste.etablissement.nom
        etablissement_biologiste_id = compte.biologiste.etablissement.id

    # infos radiologue (médecin avec spécialité radiologie)
    est_radiologue = False
    if hasattr(compte, 'medecin'):
        est_radiologue = compte.medecin.specialite.filter(nom__icontains='radiolog').exists()

    return {
        "compte_id": compte.id,
        "patient_id": proprietaire.id,
        "nom": proprietaire.nom,
        "prenom": proprietaire.prenom,
        "roles": roles,
        "est_medecin": "medecin" in roles,
        "est_assistant": "assistant" in roles,
        "est_biologiste": est_biologiste,
        "est_radiologue": est_radiologue,
        "etablissement_type": etablissement_type,
        "etablissement_nom": etablissement_nom,
        "etablissement_id": etablissement_id,
        "etablissement_biologiste_type": etablissement_biologiste_type,
        "etablissement_biologiste_nom": etablissement_biologiste_nom,
        "etablissement_biologiste_id": etablissement_biologiste_id,
    }







