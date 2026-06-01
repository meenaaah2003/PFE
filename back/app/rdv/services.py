
from core.models import Compte, Patient,Medecin, Etablissement, RendezVous,Consultation
from django.db.models import Q
from core.models import Specialite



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






def search_medecins(specialite=None, query=None):
    medecins = Medecin.objects.all()
    if specialite:
        medecins = medecins.filter(specialite__id=specialite)

    # 2️⃣ filtre secondaire : nom/prénom
    if query:
        medecins = medecins.filter(
            Q(compte__proprietaire__nom__icontains=query) |
            Q(compte__proprietaire__prenom__icontains=query)
        )

    # 3️⃣ éviter doublons (ManyToMany)
    medecins = medecins.distinct()

    # 4️⃣ format réponse front
    results = []
    for m in medecins:
        results.append({
            "id": m.id,
            "nom": f"Dr. {m.compte.proprietaire.nom} {m.compte.proprietaire.prenom}",
            "specialite": [s.nom for s in m.specialite.all()]
        })

    return results


######################




def search_etablissements(query=None, ville=None, type_etab=None):
    qs = Etablissement.objects.all()

    if query:
        qs = qs.filter(nom__icontains=query)

    if ville:
        qs = qs.filter(adresse__icontains=ville)
    if type_etab:
        qs = qs.filter(secteur=type_etab)  # "public" / "prive"

    results = []

    for e in qs:
        results.append({
            "id": e.id,
            "nom": e.nom,
            "adresse": e.adresse,
            "type": e.type
        })

    return results


###############
def get_specialites():
    
    specialites = Specialite.objects.all()
    return [{"id": s.id, "nom": s.nom} for s in specialites]

##################################
def get_patients_du_compte(compte_id):

    compte = Compte.objects.get(id=compte_id)
    
    # patients dont il est le propriétaire
    patients_propres = Patient.objects.filter(compte=compte)
    
    # patients dont il est le gestionnaire
    patients_tutores = Patient.objects.filter(gestionnaire=compte)
    
    # combiner les deux
    tous_les_patients = (patients_propres | patients_tutores).distinct()
    
    results = []
    for p in tous_les_patients:
        results.append({
            "id": p.id,
            "nom": p.nom,
            "prenom": p.prenom,
        })
    return results


######################recupere ses rdv##############
def get_patient_rendezvous(compte_id, patient_id=None, medecin_id=None):

    compte = Compte.objects.get(id=compte_id)

    # mode médecin
    if medecin_id:
        from core.models import Medecin
        medecin = Medecin.objects.get(id=medecin_id)
        rdvs = RendezVous.objects.filter(
            medecin=medecin 
        ).order_by('date')

    # mode patient
    else:
        patient = Patient.objects.get(id=patient_id)

        if patient.compte != compte and patient.gestionnaire != compte:
            raise Exception("Accès refusé")

        rdvs = RendezVous.objects.filter(
            patient_id=patient_id
        ).order_by('-date', '-heure')

    results = []
    for rdv in rdvs:
        results.append({
            "id": rdv.id,
            "date": str(rdv.date),
            "heure": str(rdv.heure)[:5],
            "statut": rdv.statut,
            "medecin_id": rdv.medecin.id,
            "medecin": f"Dr. {rdv.medecin.compte.proprietaire.nom} {rdv.medecin.compte.proprietaire.prenom}",
            "etablissement": rdv.etablissement.nom,
            "patient": f"{rdv.patient.nom} {rdv.patient.prenom}" if medecin_id else None,
        })
    return results


##############modifier rdv
def modifier_rendezvous(rdv_id, compte_id, nouvelle_date, nouvelle_heure):
    compte = Compte.objects.get(id=compte_id)
    rdv = RendezVous.objects.get(id=rdv_id)

    if rdv.patient.compte != compte and rdv.patient.gestionnaire != compte and rdv.medecin.compte!=compte:
        raise Exception("Accès refusé")

    if rdv.statut != 'prevu':
        raise Exception("Ce rendez-vous ne peut pas être modifié")
      #### retrouver la disponibilte 
    conflit = RendezVous.objects.filter(
        medecin=rdv.medecin,
        date=nouvelle_date,
        heure=nouvelle_heure,
        statut='prevu'
    ).exclude(id=rdv_id).exists()

    if conflit:
        raise Exception("Ce créneau n'est plus disponible")

    rdv.date = nouvelle_date
    rdv.heure = nouvelle_heure + ":00"
    rdv.save()

    return {"message": "Rendez-vous modifié avec succès"}


####################
def annuler_rendezvous(rdv_id, compte_id):
    compte = Compte.objects.get(id=compte_id)
    rdv = RendezVous.objects.get(id=rdv_id)

    if rdv.patient.compte != compte and rdv.patient.gestionnaire != compte and rdv.medecin.compte != compte:
        raise Exception("Accès refusé")

    if rdv.statut != 'prevu':
        raise Exception("Ce rendez-vous ne peut pas être annulé")

    rdv.statut = 'annule'
    rdv.save()

    return {"message": "Rendez-vous annulé avec succès"}   

###################################
def assurer_rdv(rdv_id,medecin_id):
    
    rdv = RendezVous.objects.get(id=rdv_id)
    if rdv.medecin_id != medecin_id:
        raise Exception("Accès refusé")
    rdv.statut= 'termine'
    rdv.save()


##############################
def get_medecins_du_patient(patient_id, compte_id):
    compte = Compte.objects.get(id=compte_id)
    patient = Patient.objects.get(id=patient_id)

    if patient.compte != compte and patient.gestionnaire != compte:
        raise Exception("Accès refusé")

    consultations = Consultation.objects.filter(
        patient_id=patient_id
    ).select_related('medecin').distinct()

    medecins_vus = {}
    for c in consultations:
        m = c.medecin
        if m.id not in medecins_vus:
            medecins_vus[m.id] = {
                "id": m.id,
                "nom": f"Dr. {m.compte.proprietaire.nom} {m.compte.proprietaire.prenom}",
                "specialite": [s.nom for s in m.specialite.all()]
            }

    return list(medecins_vus.values())

