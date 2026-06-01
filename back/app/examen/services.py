from core.models import SessionExamens, Examen, ImageriePrescrite, BilanAnalyse, Patient, Compte,Consultation,TypeImagerie,TypeAnalyse
from core.models import MedecinEtablissement
def get_sessions_patient(patient_id, compte_id):
    compte = Compte.objects.get(id=compte_id)
    patient = Patient.objects.get(id=patient_id)
    print("patient:", patient)
    print("compte:", compte)
    print("gestionnaire:", patient.gestionnaire)

    # accepte le proprio, le gestionnaire OU un médecin
    est_proprio = patient.compte == compte
    est_gestionnaire = patient.gestionnaire == compte
    est_medecin = hasattr(compte, 'medecin')
    

    if not (est_proprio or est_gestionnaire or est_medecin):
        raise Exception("Accès refusé")
    
    sessions = SessionExamens.objects.filter(
        patient_id=patient_id,
        parent__isnull=True
    ).order_by('-date')
    print("sessions:", sessions)

    results = []
    for s in sessions:
        # compter les examens
        examens = s.examens.all()
        
        # vérifier si tous les résultats sont disponibles
        bilans = BilanAnalyse.objects.filter(examen_ptr__session=s)
        imageries = ImageriePrescrite.objects.filter(examen_ptr__session=s)
        
        total = examens.count()
        avec_resultat = (
            bilans.exclude(resultat=None).exclude(resultat="").count() +
            imageries.filter(images__isnull=False).distinct().count()
        )

        results.append({
    "id": s.id,
    "date": s.date.strftime("%d/%m/%Y %H:%M") if s.date else None,
    "labo": s.labo.nom if s.labo else None,
    "medecin": f"Dr. {s.medecin.compte.proprietaire.nom} {s.medecin.compte.proprietaire.prenom}" if s.medecin else None,
    "prescrite": s.medecin is not None,
    "type": s.type,  
    "total_examens": total,
    "avec_resultat": avec_resultat,
})

    return results


def get_session_detail(session_id, compte_id):
    compte = Compte.objects.get(id=compte_id)
    session = SessionExamens.objects.get(id=session_id)
    patient = session.patient

    # accepte le proprio, le gestionnaire OU un médecin
    est_proprio = patient.compte == compte
    est_gestionnaire = patient.gestionnaire == compte
    est_medecin = hasattr(compte, 'medecin')
    

    if not (est_proprio or est_gestionnaire or est_medecin):
        raise Exception("Accès refusé")
    

    examens = []

    # Bilans
    for b in BilanAnalyse.objects.filter(examen_ptr__session=session):
        examens.append({
            "id": b.id,
            "nom": b.nom,
            "type": "bilan",
            "resultat": b.resultat,
            "unite": b.type.unite if b.type else None,        
        "valeur_min": b.type.valeur_min if b.type else None,  
        "valeur_max": b.type.valeur_max if b.type else None, 
            "disponible": b.resultat is not None and b.resultat != ""
        })

    # Imageries
    for i in ImageriePrescrite.objects.filter(examen_ptr__session=session):
        examens.append({
            "id": i.id,
            "nom": i.nom,
            "type": "imagerie",
            "partie_corps": i.partie_corps,
            "images": [
    img.image.url
    for img in i.images.all()
],

            "rapport": i.rapport if i.rapport else None,
            "disponible": i.images.exists()
        })

    return {
        "id": session.id,
        "date": session.date.strftime("%d/%m/%Y %H:%M") if session.date else None,
        "labo": session.labo.nom if session.labo else None,
        "medecin": f"Dr. {session.medecin.compte.proprietaire.nom} {session.medecin.compte.proprietaire.prenom}" if session.medecin else None,
        "prescrite": session.medecin is not None,
        "type": session.type,
        "interpretation": session.interpretation,
        "examens": examens
    }

#######################
def get_sessions_consultation(consultation_id, compte_id):
    compte = Compte.objects.get(id=compte_id)
    consultation = Consultation.objects.get(id=consultation_id)
    patient = consultation.patient
    print("consultation_id:", consultation_id)
    print("sessions:", SessionExamens.objects.filter(consultation=consultation))
    # accepte le proprio, le gestionnaire OU un médecin
    est_proprio = patient.compte == compte
    est_gestionnaire = patient.gestionnaire == compte
    est_medecin = hasattr(compte, 'medecin')
    

    if not (est_proprio or est_gestionnaire or est_medecin):
        raise Exception("Accès refusé")
    

    sessions = SessionExamens.objects.filter(consultation=consultation)

    results = []
    for s in sessions:
        bilans = BilanAnalyse.objects.filter(examen_ptr__session=s)
        imageries = ImageriePrescrite.objects.filter(examen_ptr__session=s)
        total = s.examens.count()
        avec_resultat = (
            bilans.exclude(resultat=None).exclude(resultat="").count() +
            imageries.filter(images__isnull=False).distinct().count()
        )
        results.append({
            "id": s.id,
            "date": s.date.strftime("%d/%m/%Y %H:%M") if s.date else None,
            "type": s.type,
            "total_examens": total,
            "avec_resultat": avec_resultat,
        })

    return results


###################creation de session par medecin dapres un consultation##################

def create_session(request,data,consultation_id):
     consultation = get_object_or_404(Consultation, id=consultation_id)
     session = SessionExamens.objects.create(
        patient=consultation.patient,   
        medecin=consultation.medecin,    
        consultation=consultation,
        type= data.type,
        statut='prescrite'
     )
     examens_crees = []
     for examen_data in data.examens:
        result = create_examen(request, session, examen_data)
        examens_crees.append(result) 
     return {
         "id" : session.id,
         "patient": str(session.patient),
         "type":session.type,
         "examens": examens_crees 
     }


############################## creation dexamens par medecin
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError

def create_examen(request,session,data):

    type = session.type
    if type =='analyse':
       type_analyse = get_object_or_404(TypeAnalyse, id=data.type_id)
       examen = BilanAnalyse.objects.create(
        session = session,
        nom=type_analyse.nom,
        type = type_analyse,

    )
       return {
            "id": examen.id,
            "type": str(examen.type),
        }
    elif type == 'imagerie':
        type_imagerie = get_object_or_404(TypeImagerie,id = data.type_id)
        examen= ImageriePrescrite.objects.create(
            session = session,
            type = type_imagerie,
            nom=type_imagerie.nom,
            partie_corps = data.partie_corps
        )
        return {
            "id": examen.id,
            "type": str(examen.type),
            "partie_corps": examen.partie_corps,
        }

    else:
        raise ValidationError("Type de session invalide.")
    



def get_types_analyse():
    from core.models import TypeAnalyse
    return [{"id": t.id, "nom": t.nom} for t in TypeAnalyse.objects.all()]

def get_types_imagerie():
    from core.models import TypeImagerie
    return [{"id": t.id, "nom": t.nom} for t in TypeImagerie.objects.all()]
###############recuperation de session patient pour l'establissement #############
def get_sessions_by_patient(patient_id, type_etablissement):
    sessions = SessionExamens.objects.filter(
        patient_id=patient_id,
        type=type_etablissement,
        statut='prescrite'
    )

    results = []
    for s in sessions:
        results.append({
            "id": s.id,
            "patient": str(s.patient),
            "type": s.type,
            "statut": s.statut,
            "date": s.date.strftime("%d/%m/%Y %H:%M") if s.date else None,
            "medecin": f"Dr. {s.medecin.compte.proprietaire.nom} {s.medecin.compte.proprietaire.prenom}" if s.medecin else None,
             "date_consultation": s.consultation.date.strftime("%d/%m/%Y") if s.consultation else None,
            "examens": [
                {"id": e.id, "nom": e.nom} for e in s.examens.filter(statut='non_reserve')
            ]
        })

    return results

################sous session (reservation)#################
from django.utils import timezone
def reserver_session(request, session_id, data):
    # 1. Récupérer la session principale
    session = get_object_or_404(SessionExamens, id=session_id)
    
    # 2. Créer la sous session
    sous_session = SessionExamens.objects.create(
        parent=session,
        patient=session.patient,
        medecin=session.medecin,
        type=session.type,
        labo_id=data.labo_id,
        statut='en_attente',
         date=timezone.now()
    )
    
    # 3. Lier les examens à la sous session et changer leur statut
    Examen.objects.filter(id__in=data.examen_ids).update(
       sous_session=sous_session,
       statut='reserve'
    )
    
    examens_restants = session.examens.filter(statut='non_reserve').count()
    if examens_restants == 0:
        session.statut = 'en_attente'
        session.save()
        
    return {
        "id": sous_session.id,
        "statut": sous_session.statut,
        "labo": str(sous_session.labo),
        "examens": [
            {"id": e.id, "nom": e.nom} for e in sous_session.examens.all()
        ]
    }

##################################recupere les sessions en attente
def get_sous_sessions_en_cours(compte_id):
        compte = Compte.objects.get(id=compte_id)
        etablissement = compte.assistant.etablissement
    
        sous_sessions = SessionExamens.objects.filter(
           labo=etablissement,
           parent__isnull=False,
           statut='en_attente'
        ).order_by('date')
        results = []
        for s in sous_sessions:
          results.append({
            "id": s.id,
            "patient": str(s.patient),
            "type": s.type,
            "statut": s.statut,
            "date_reservation": s.date.strftime("%d/%m/%Y") if s.date else None,
            "medecin": f"Dr. {s.parent.medecin.compte.proprietaire.nom} {s.parent.medecin.compte.proprietaire.prenom}" if s.parent and s.parent.medecin else None,

            "examens": [{"id": e.id, "nom": e.nom} for e in s.examens_reserves.all()]
          })
      
        return results

#############################saise de resulatat analyse #############
def saisir_resultats_analyse(sous_session_id, data):
    sous_session = get_object_or_404(SessionExamens, id=sous_session_id)
    
    for resultat in data.resultats:
        examen = get_object_or_404(BilanAnalyse, id=resultat.examen_id)
        examen.resultat = resultat.valeur
        examen.save()

    # ✅ vérifier via BilanAnalyse pas Examen
    tous_saisis = not BilanAnalyse.objects.filter(
        session=sous_session,
        resultat__isnull=True
    ).exists()
    
    if tous_saisis:
        sous_session.statut = 'resultats_saisis'
        sous_session.save()

    return {"success": True}


########################upload de limage par lassistant imagerie

from django.utils import timezone
from core.models import ImageriePrescrite, ImageExamen

def upload_images_imagerie(request, examen_id, images, compte_id):
    try:
        examen = ImageriePrescrite.objects.get(id=examen_id)
    except ImageriePrescrite.DoesNotExist:
        raise Exception("Examen introuvable")
    
    uploaded = []
    for img_file in images:
        img = ImageExamen.objects.create(
            examen=examen,
            image=img_file
        )
        uploaded.append({
            "id": img.id,
            "url": img.image.url
        })
    
    examen.resultat_par_id = compte_id
    examen.resultat_le = timezone.now()
    examen.save()

    # ✅ vérifier si TOUS les examens ont une image
    sous_sess = examen.sous_session
    if sous_sess:
        tous_uploades = all(
            e.imagerieprescrite.images.exists() 
            for e in Examen.objects.filter(sous_session=sous_sess)
        )
        if tous_uploades:
            sous_sess.statut = 'resultats_saisis'
            sous_sess.save()

    return {
        "examen_id": examen.id,
        "images": uploaded
    }

################## recuperer la session a interpreter 
def get_sessions_a_interpreter(compte_id):
    compte = Compte.objects.get(id=compte_id)
    etablissement = compte.biologiste.etablissement
    
    sous_sessions = SessionExamens.objects.filter(
        labo=etablissement,
        parent__isnull=False,
        type='analyse',
        statut='resultats_saisis'
    ).order_by('date')
    
    results = []
    for s in sous_sessions:
        examens = []
        for e in s.examens.all():
            try:
                bilan = e.bilanalyse
                examens.append({
                    "id": e.id,
                    "nom": e.nom,
                    "resultat": bilan.resultat,
                    "unite": bilan.type.unite if bilan.type else None,
                    "valeur_min": bilan.type.valeur_min if bilan.type else None,
                    "valeur_max": bilan.type.valeur_max if bilan.type else None,
                })
            except:
                pass
        
        results.append({
            "id": s.id,
            "patient": str(s.patient),
            "medecin": f"Dr. {s.parent.medecin.compte.proprietaire.nom} {s.parent.medecin.compte.proprietaire.prenom}" if s.parent and s.parent.medecin else None,
            "date_reservation": s.date.strftime("%d/%m/%Y") if s.date else None,
            "examens": examens,
            "interpretation": s.interpretation
        })
    
    return results

######################################saisir l'interpretaion
from django.utils import timezone

def saisir_interpretation(compte_id, sous_session_id, interpretation):
    compte = Compte.objects.get(id=compte_id)
    sous_session = get_object_or_404(SessionExamens, id=sous_session_id)
    
    sous_session.interpretation = interpretation
    sous_session.interpretation_par = compte
    sous_session.interpretation_le = timezone.now()
    sous_session.statut = 'terminee'
    sous_session.save()

    # vérifier si toutes les sous sessions sont terminées
    session_principale = sous_session.parent
    toutes_terminees = not session_principale.sous_sessions.exclude(statut='terminee').exists()
    if toutes_terminees:
        session_principale.statut = 'terminee'
        session_principale.save()

    return {"success": True}

####################################recupere les examens a rappaorter


def get_examens_a_rapporter(compte_id):
    compte = Compte.objects.get(id=compte_id)
    medecin = compte.medecin
    
    # récupérer l'établissement imagerie du radiologue
    medecin_etab = MedecinEtablissement.objects.filter(
        medecin=medecin,
        etablissement__type='imagerie',
        statut='valide'
    ).first()
    
    if not medecin_etab:
        return []
    
    sous_sessions = SessionExamens.objects.filter(
        labo=medecin_etab.etablissement,
        parent__isnull=False,
        type='imagerie',
        statut='resultats_saisis'
    ).order_by('date')
    
    results = []
    for s in sous_sessions:
        examens = []
        for e in s.examens.all():
            try:
                imagerie = e.imagerieprescrite
                examens.append({
                    "id": e.id,
                    "nom": e.nom,
                    "partie_corps": imagerie.partie_corps,
                    "resultat_image": imagerie.resultat_image.url if imagerie.resultat_image else None,
                    "rapport": imagerie.rapport,
                })
            except:
                pass
        
        results.append({
            "id": s.id,
            "patient": str(s.patient),
            "medecin": f"Dr. {s.parent.medecin.compte.proprietaire.nom} {s.parent.medecin.compte.proprietaire.prenom}" if s.parent and s.parent.medecin else None,
            "date_reservation": s.date.strftime("%d/%m/%Y") if s.date else None,
            "examens": examens,
        })
    
    return results

###########################saisir le rapport 
def saisir_rapport_imagerie(compte_id, sous_session_id, data):
    sous_session = get_object_or_404(SessionExamens, id=sous_session_id)
    
    for rapport in data.rapports:
        examen = get_object_or_404(ImageriePrescrite, id=rapport.examen_id)
        examen.rapport = rapport.valeur
        examen.save()

    sous_session.statut = 'terminee'
    sous_session.save()

    # vérifier si toutes les sous sessions sont terminées
    session_principale = sous_session.parent
    toutes_terminees = not session_principale.sous_sessions.exclude(statut='terminee').exists()
    if toutes_terminees:
        session_principale.statut = 'terminee'
        session_principale.save()

    return {"success": True}