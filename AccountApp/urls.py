from django.urls import path

from .views import *

urlpatterns = [
    path('home/', home, {'name': 'visiteur'}, name='homePage'),
    path('home/<str:name>/', home, name='homePageName'),
    path('specialities/', list_specialities, name='listSpecialities'),
    path('specialities/<int:id>/', detail_speciality, name='detailSpeciality'),
    path('specialities/classview/', ListSpecialitiesView.as_view(), name='listSpecialitiesClassView'),
    path('specialities/create/', AddSpecialityView.as_view(), name='createSpeciality'),
]
