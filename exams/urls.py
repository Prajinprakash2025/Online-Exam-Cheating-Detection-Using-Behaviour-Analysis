from django.urls import path

from . import views

urlpatterns = [
    path("", views.exam_list, name="exam_list"),
    path("<int:pk>/", views.exam_detail, name="exam_detail"),
    path("submission/<int:pk>/", views.exam_result, name="exam_result"),
    # management
    path("manage/", views.manage_list, name="manage_exams"),
    path("manage/create/", views.manage_create, name="manage_exam_create"),
    path("manage/<int:pk>/edit/", views.manage_edit, name="manage_exam_edit"),
]
