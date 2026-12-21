from django.urls import path
from . import views

app_name= "moons"

urlpatterns = [
    path('', views.main, name='main'),
    path('list/', views.list_members, name="list"),
    path("create/", views.create_form, name="create_form"),
    path("create/save/",views.create,name="create"),
    path("<int:member_id>/delete/", views.delete, name="delete"),
    path("<int:member_id>/update/", views.update, name="update"),
    path("<int:member_id>/updateform/", views.update_form, name="update_form"),
    path("<int:member_id>/", views.detail, name="detail"),
    path('statis/', views.statis, name='statis'),
]