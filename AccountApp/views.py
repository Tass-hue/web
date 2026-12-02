from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.utils.html import escape

from .models import Specialty
from django.views.generic import ListView, CreateView
from django.urls import reverse_lazy

def home(req, name):
    return HttpResponse(f"Hello {escape(name)}!!")

def list_specialities(req):
    liste = Specialty.objects.all()
    return render(req, "liste.html", {"specialities": liste})

def detail_speciality(req, id):
    try:
        spec = Specialty.objects.get(pk=id)
    except Specialty.DoesNotExist:
        raise Http404("Speciality does not exist")
    # related_name="doctors" dans le modèle Doctor : spec.doctors, pas spec.doctor_set
    liste_doc = spec.doctors.all()
    return render(req, "detail_speciality.html", {"speciality": spec, "doctors": liste_doc})

class ListSpecialitiesView(ListView):
    model = Specialty
    template_name = 'liste.html'
    context_object_name = 'specialities'

class AddSpecialityView(CreateView):
    model = Specialty
    template_name = 'form.html'
    fields = '__all__'
    success_url = reverse_lazy('listSpecialities')