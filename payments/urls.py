from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('', views.payment_list, name='list'),
    path('crear/<str:type>/<int:object_id>/', views.create_payment, name='create'),
    path('mp/success/', views.mp_success, name='mp_success'),
    path('mp/failure/', views.mp_failure, name='mp_failure'),
    path('mp/pending/', views.mp_pending, name='mp_pending'),
    path('mp/webhook/', views.mp_webhook, name='mp_webhook'),
]
