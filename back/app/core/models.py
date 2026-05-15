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


# ================================
#  Medecin
# ================================
class Medecin(models.Model):
    compte = models.OneToOneField(Compte, on_delete=models.CASCADE, related_name='medecin')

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
    responsable = models.OneToOneField(
    Compte,
    on_delete=models.CASCADE,
    related_name='etablissement',
    null=True,
    blank=True
)
    nom = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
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
    remarque = models.TextField(null=True, blank=True)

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





# ================================
# 🧪 Examen
# ================================
class Examen(models.Model):

    consultation = models.ForeignKey(
        Consultation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='examens'
    )

    rdv = models.OneToOneField(
    RendezVous,
    on_delete=models.SET_NULL,
    null=True,
    blank=True
)

    nom = models.CharField(max_length=200)
    date = models.DateTimeField()

#==========================================
class TypeImagerie(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom
    

#=======================================
class ImageriePrescrite(Examen):
    type = models.ForeignKey(TypeImagerie, on_delete= models.CASCADE)
    resultat_image = models.ImageField(
        upload_to='examens/imagerie/',
        null=True,
        blank=True
    )
    partie_corps = models.CharField(max_length=100)



    
#==================================================
class BilanAnalyse(Examen):
    resultat = models.TextField(
        null=True,
        blank=True
        )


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