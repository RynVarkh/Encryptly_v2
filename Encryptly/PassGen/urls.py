from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('vault/', views.password_list, name='list'),
    path('generate/', views.generate_api, name='generate'),
    path('save/', views.save_password, name='save'),
    path('delete/<int:password_id>/', views.delete_password, name='delete'),
]