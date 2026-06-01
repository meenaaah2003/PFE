from django.contrib import admin
from .models import *

@admin.register(Compte)
class CompteAdmin(admin.ModelAdmin):
    filter_horizontal = ('roles',)
    list_display = ('email', 'get_roles')

    def get_roles(self, obj):
        return ", ".join([r.nom for r in obj.roles.all()])
    get_roles.short_description = "Rôles"


admin.site.register(Role)
admin.site.register(Patient)
admin.site.register(Medecin)
admin.site.register(Etablissement)
admin.site.register(MedecinEtablissement)
admin.site.register(RendezVous)
admin.site.register(Consultation)
admin.site.register(Examen)
admin.site.register(ImageriePrescrite)
admin.site.register(BilanAnalyse)
admin.site.register(Notification)
admin.site.register(Message)
admin.site.register(SessionExamens)