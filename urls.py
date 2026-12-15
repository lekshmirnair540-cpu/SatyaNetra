from django.urls import path
from detector import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("detector/", views.detector, name="detector"),
    path("history/", views.history, name="history"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("predict/", views.predict, name="predict"),
]
