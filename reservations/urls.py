from django.urls import path
from . import views

app_name = 'reservations'

urlpatterns = [
    path('', views.reservation_list, name='list'),
    path('nueva/<int:slot_id>/', views.create_reservation, name='create'),
    path('<int:pk>/cancelar/', views.cancel_reservation, name='cancel'),
]
