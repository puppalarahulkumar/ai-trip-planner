
from django.urls import path

from api.views import MapsView

urlpatterns=[
    path("maps",MapsView.as_view(),name="maps")
]