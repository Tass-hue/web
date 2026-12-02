from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


class AppointmentInline(admin.StackedInline):
    """Historique des rendez-vous, affiché dans la fiche du patient."""
    model = Appointment
    extra = 0
    fields = ('doctor', 'appointment_date', 'duration_minutes', 'status', 'reason', 'prescription')
    autocomplete_fields = ('doctor',)


class DateRangeFilter(admin.SimpleListFilter):
    title = "date du rendez-vous"
    parameter_name = 'periode'

    def lookups(self, request, model_admin):
        return (
            ('today', "Today"),
            ('week', "This week"),
            ('upcoming','Upcoming'),
        )



    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today)
        if self.value() == 'week':
            start = today - timedelta(days=today.weekday())  # 
            end = start + timedelta(days=6)                   
            return queryset.filter(appointment_date__date__range=(start, end))
        if self.value() == 'upcoming':
            return queryset.filter(appointment_date__gte=timezone.now())
        return queryset


@admin.action(description="Confirmer les rendez-vous sélectionnés")
def confirm_appointments(modeladmin, request, queryset):
    updated = queryset.update(status=Appointment.Status.CONFIRMED)
    modeladmin.message_user(request, f"{updated} rendez-vous confirmé(s).")


@admin.action(description="Annuler les rendez-vous sélectionnés")
def cancel_appointments(modeladmin, request, queryset):
    updated = queryset.update(status=Appointment.Status.CANCELLED)
    modeladmin.message_user(request, f"{updated} rendez-vous annulé(s).")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_date', 'doctor', 'patient', 'duration_minutes', 'status')
    list_filter = ('status', 'doctor', DateRangeFilter)
    search_fields = (
        'patient__last_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__license_number',
    )
    ordering = ('-appointment_date',)
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('doctor', 'patient')
    list_per_page = 20
    actions = [confirm_appointments, cancel_appointments]
    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        ("Planification", {"fields": ("appointment_date", "duration_minutes", "status")}),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
