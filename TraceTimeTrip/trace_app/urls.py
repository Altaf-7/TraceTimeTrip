from django.urls import path
from . import views

urlpatterns = [
    path("", views.plan_trip, name="plan_trip"),
]
