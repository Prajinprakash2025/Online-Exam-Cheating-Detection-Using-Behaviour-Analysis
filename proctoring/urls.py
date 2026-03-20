from django.urls import path

from . import views

urlpatterns = [
    path("session/<int:pk>/ingest/", views.ingest_frame, name="proctor_ingest"),
    path("session/<int:pk>/screen-exit/", views.screen_exit, name="proctor_screen_exit"),
    path("dashboard/", views.dashboard, name="proctor_dashboard"),
]
