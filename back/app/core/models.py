from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import BaseUserManager


class CompteManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email obligatoire")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        return self.create_user(email, password, **extra_fields)
# ================================
#  Compte (User principal)
# ================================
class Compte(AbstractUser):
    username = None
    first_name = None
    last_name = None
    email = models.EmailField(unique=True)


    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)

    roles = models.ManyToManyField('Role', related_name='comptes')
    objects = CompteManager() 

    def __str__(self):
        return self.email


# ================================
#  Role (multi-rôles)
# ================================
class Role(models.Model):
    nom = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nom


# ================================
#  Patient
# ================================
class Patient(models.Model):

    # propriétaire du compte
    compte = models.OneToOneField(
        Compte,
        on_delete=models.CASCADE,
        related_name='proprietaire'
    )
    #  gestionnaire OBLIGATOIRE
    gestionnaire = models.ForeignKey(
        Compte,
        on_delete=models.CASCADE,
        related_name='patients_geres'
    )

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()

    sexe = models.CharField(max_length=1, choices=[
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ])

    groupe_sanguin = models.CharField(
        max_length=3,
        choices=[
            ('A+', 'A+'), ('A-', 'A-'),
            ('B+', 'B+'), ('B-', 'B-'),
            ('AB+', 'AB+'), ('AB-', 'AB-'),
            ('O+', 'O+'), ('O-', 'O-'),
        ],
        null=True,
        blank=True
    )
    lieu_naissance = models.CharField(max_length=255)
    nin = models.CharField(max_length=20, unique=True, null=True, blank=True)

    def __str__(self):
        return f"{self.nom} {self.prenom}"
    


    ####################################
class Specialite(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom


# ================================
#  Medecin
# ================================
class Medecin(models.Model):
    compte = models.OneToOneField(Compte, on_delete=models.CASCADE, related_name='medecin')
    specialite = models.ManyToManyField(
        Specialite,
        null=True,
        blank=True
    )
    numero_ordre = models.CharField(max_length=50, unique=True)
    diplome = models.FileField(upload_to='documents/medecins/')
    carte_professionnelle = models.FileField(upload_to='documents/medecins/')

    def __str__(self):
        return self.compte.email


# ================================
# 🏥 Etablissement
# ================================
class Etablissement(models.Model):
    TYPE_CHOICES = [
        ('labo', 'Laboratoire'),
        ('imagerie', 'Imagerie'),
        ('hopital', 'Hôpital'),
        ('clinique', 'Clinique'),
    ]
    SECTEUR_CHOICES = [
    ('public', 'Public'),
    ('prive', 'Privé'),
    ]
    responsable = models.OneToOneField(
    Compte,
    on_delete=models.CASCADE,
    related_name='etablissement',
    null=True,
    blank=True
)
    nom = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    
    secteur = models.CharField(max_length=10, choices=SECTEUR_CHOICES, null=True, blank=True)
    adresse = models.TextField()

    def __str__(self):
        return self.nom


# ================================
# 🔗 Medecin ↔ Etablissement
# ================================
class MedecinEtablissement(models.Model):
    medecin = models.ForeignKey(Medecin, on_delete=models.CASCADE)
    etablissement = models.ForeignKey(Etablissement, on_delete=models.CASCADE)
    

    statut = models.CharField(max_length=20, choices=[
        ('en_attente', 'En attente'),
        ('valide', 'Validé'),
        ('refuse', 'Refusé'),
    ], default='en_attente')

    class Meta:
        unique_together = ('medecin', 'etablissement')

# ================================
# 📅 Rendez-vous
# ================================
class RendezVous(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    medecin = models.ForeignKey(Medecin, on_delete=models.SET_NULL, null=True)
    etablissement = models.ForeignKey(Etablissement, on_delete=models.CASCADE)

    date = models.DateField()
    heure = models.TimeField()

    statut = models.CharField(max_length=10, choices=[
        ('prevu', 'Prévu'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
    ], default='prevu')


# ================================
# 🩺 Consultation
# ================================
class Consultation(models.Model):
    medecin = models.ForeignKey(Medecin, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    rdv = models.OneToOneField(
        RendezVous,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    date = models.DateTimeField()
    symptomes = models.TextField()
    diagnostic = models.TextField()
    recommandations = models.TextField(blank=True)
    visibilite = models.CharField(
        max_length=20,
        choices=[
            ('patient', 'Patient seulement'),
            ('medecins', 'Médecins seulement'),
            ('publique', 'Publique'),
        ],
        default='patient'
    )
    prescription = models.TextField(blank=True)

    def __str__(self):
        return f"{self.patient} - {self.date}"
    
    #########################################
class SessionExamens(models.Model):
    TYPE_CHOICES = [
        ('analyse', 'Analyse'),
        ('imagerie', 'Imagerie'),
    ]
    STATUS_CHOICES = [
        ('prescrite', 'Prescrite'),
        ('en_attente', 'En attente'),
        ('resultats_saisis', 'Résultats saisis'),
        ('terminee', 'Terminée'),]
    parent = models.ForeignKey(
    'self',
    null=True,
    blank=True,
    on_delete=models.CASCADE,
    related_name='sous_sessions'
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='sessions_examens'
    )
    medecin = models.ForeignKey(
        Medecin,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='sessions_prescrites'
    )
    consultation = models.ForeignKey(
        Consultation,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='sessions_examens'
    )
    rdv = models.OneToOneField(
        RendezVous,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='session_examens'
    )
    labo = models.ForeignKey(
        Etablissement,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='sessions_examens'
    )
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, null=True, blank=True)
    date = models.DateTimeField( null = True,blank=True)

    # interprétation générale (pour les bilans)
    interpretation = models.TextField(null=True, blank=True)
    interpretation_par = models.ForeignKey(
        Compte,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='interpretations_saisies'
    )
    interpretation_le = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='prescrite'
    )

    def __str__(self):
        return f"Session {self.patient} - {self.date}"

# ================================
# 🧪 Examen
# ================================
class Examen(models.Model):
    STATUTS_EXAMEN = [
    ('non_reserve', 'Non réservé'),
    ('reserve', 'Réservé'),
    ('termine', 'Terminé'),
     ]

    statut = models.CharField(
    max_length=20,
    choices=STATUTS_EXAMEN,
    default='non_reserve'
   )
    session = models.ForeignKey(
        SessionExamens,
        on_delete=models.CASCADE,
        related_name='examens',
        null=True,
        blank=True
    )
    sous_session = models.ForeignKey(
    'SessionExamens',
    null=True,
    blank=True,
    on_delete=models.SET_NULL,
    related_name='examens_reserves'
)
    
    nom = models.CharField(max_length=200)
    

    # traçabilité
    resultat_par = models.ForeignKey(
        Compte,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='examens_saisis'
    )
    resultat_le = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.nom

    

#==========================================
class TypeImagerie(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom
    


#=======================================
class ImageriePrescrite(Examen):
    type = models.ForeignKey(TypeImagerie, on_delete=models.CASCADE)
    
    partie_corps = models.CharField(max_length=100)
    rapport = models.TextField(null=True, blank=True)  

#===========================================================
class ImageExamen(models.Model):
    examen = models.ForeignKey(
        ImageriePrescrite,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(upload_to='examens/imagerie/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
#################################################
class TypeAnalyse(models.Model):
    nom = models.CharField(max_length=200)  # ex: "Glycémie", "NFS", "CRP"
    unite = models.CharField(max_length=50, null=True, blank=True)  # ex: "mg/dL"
    valeur_min = models.FloatField(null=True, blank=True)
    valeur_max = models.FloatField(null=True, blank=True)
    
    def __str__(self):
        return self.nom
    
#==================================================
class BilanAnalyse(Examen):
    type = models.ForeignKey(TypeAnalyse, on_delete=models.CASCADE,null=True, blank=True)
    resultat = models.TextField(null=True, blank=True)


# ================================
# Notification
# ================================
class Notification(models.Model):
    TYPE_CHOICES = [
        ('normal', 'Normal'),
        ('alerte', 'Alerte'),
    ]

    type = models.CharField(max_length=10, choices=TYPE_CHOICES)

    # qui envoie (NULL = système)
    sender = models.ForeignKey(
        Compte,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='sent_notifications'
    )

    # qui reçoit
    receivers = models.ManyToManyField(
        Compte,
        related_name='notifications'
    )

    # source (optionnelle)
    examen = models.ForeignKey(
        Examen,
        null=True,
        blank=True,
        on_delete=models.CASCADE
    )

    rdv = models.ForeignKey(
        RendezVous,
        null=True,
        blank=True,
        on_delete=models.CASCADE
    )
    patient = models.ForeignKey(
        Patient,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name= 'notifications'
        )

    message = models.TextField()
    lu = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True, db_index=True)

# ================================
# 💬 Message
# ================================
class Message(models.Model):
    expediteur = models.ForeignKey(
        Compte,
        on_delete=models.CASCADE,
        related_name='messages_envoyes'
    )
    destinataire = models.ForeignKey(
        Compte,
        on_delete=models.CASCADE,
        related_name='messages_recus'
    )

    contenu = models.TextField()
    date = models.DateTimeField(auto_now_add=True)


#===========================================
#assistant etablissement
#================================================
class AssistantEtablissement(models.Model):
    compte = models.OneToOneField(
        Compte,
        on_delete=models.CASCADE,
        related_name='assistant'
    )
    etablissement = models.ForeignKey(
        Etablissement,
        on_delete=models.CASCADE,
        related_name='assistants'
    )

    def __str__(self):
        return f"{self.compte} - {self.etablissement}"


class Biologiste(models.Model):
    compte = models.OneToOneField(
        Compte,
        on_delete=models.CASCADE,
        related_name='biologiste'
    )
    etablissement = models.ForeignKey(
        Etablissement,
        on_delete=models.CASCADE,
        related_name='biologistes'
    )

    def __str__(self):
        return f"{self.compte} - {self.etablissement}"
