from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum
from django.utils import timezone

from AppointmentApp.admin import AppointmentInline
from AppointmentApp.models import Appointment

from .models import Doctor, Patient, Specialty, User


@admin.register(User)
class UserAdminPerso(UserAdmin):
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Informations ", {"fields": ("first_name", "last_name", "email")}),
    )


class PasswordOnCreateMixin:
    """Ajoute le mot de passe (haché) au formulaire « Ajouter » de Doctor et Patient.
    Pour le modifier ensuite, passer par « Utilisateurs »."""

    add_form = None  # formulaire de création, défini dans chaque admin
    password_fieldset = ("Mot de passe", {"fields": ("password1", "password2")})

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if obj is None:
            return (fieldsets[0], self.password_fieldset, *fieldsets[1:])
        return fieldsets

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs['form'] = self.add_form
        return super().get_form(request, obj, **kwargs)


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)


class DoctorCreationForm(UserCreationForm):
    """Formulaire « Ajouter » : UserCreationForm vérifie les deux mots de passe
    puis enregistre le mot de passe haché (set_password)."""

    class Meta(UserCreationForm.Meta):
        model = Doctor


class PatientCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Patient


@admin.register(Doctor)
class DoctorAdmin(PasswordOnCreateMixin, admin.ModelAdmin):
    add_form = DoctorCreationForm
    list_display = ('last_name', 'first_name', 'license_number', 'phone', 'confirmed_minutes_today')
    list_filter = ('specialties',)
    search_fields = ('license_number', 'last_name', 'first_name')
    ordering = ('last_name',)
    filter_horizontal = ('specialties',)
    list_per_page = 20
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Médecin", {"fields": ("license_number", "phone", "specialties")}),
    )

    def get_readonly_fields(self, request, obj=None):
        # license_number n'est plus modifiable après la création
        return ('license_number',) if obj else ()

    @admin.display(description="Durée confirmée aujourd'hui (min)")
    def confirmed_minutes_today(self, obj):
        total = obj.appointments.filter(
            status=Appointment.Status.CONFIRMED,
            appointment_date__date=timezone.localdate(),
        ).aggregate(total=Sum('duration_minutes'))['total']
        return total or 0


@admin.register(Patient)
class PatientAdmin(PasswordOnCreateMixin, admin.ModelAdmin):
    add_form = PatientCreationForm
    list_display = ('last_name', 'first_name', 'national_id', 'phone', 'birth_date')
    search_fields = ('last_name', 'first_name', 'national_id')
    ordering = ('last_name',)
    list_per_page = 20
    inlines = [AppointmentInline]
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )

    def get_readonly_fields(self, request, obj=None):
        # national_id n'est plus modifiable après la création
        return ('national_id',) if obj else ()
