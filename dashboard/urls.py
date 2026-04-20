from django.urls import path
from . import views

app_name = 'panel'

urlpatterns = [
    path('', views.index, name='index'),

    # Actividades
    path('actividades/', views.activity_list, name='activity_list'),
    path('actividades/nueva/', views.activity_create, name='activity_create'),
    path('actividades/<int:pk>/', views.activity_detail, name='activity_detail'),
    path('actividades/<int:pk>/editar/', views.activity_edit, name='activity_edit'),
    path('actividades/<int:pk>/toggle/', views.activity_toggle, name='activity_toggle'),
    path('actividades/<int:activity_pk>/horarios/nuevo/', views.schedule_create, name='schedule_create'),
    path('horarios/<int:pk>/eliminar/', views.schedule_delete, name='schedule_delete'),
    path('actividades/<int:activity_pk>/generar-turnos/', views.generate_slots, name='generate_slots'),
    path('turnos/<int:pk>/eliminar/', views.slot_delete, name='slot_delete'),

    # Socios
    path('socios/', views.member_list, name='member_list'),
    path('socios/nuevo/', views.member_add, name='member_add'),
    path('socios/<int:pk>/', views.member_detail, name='member_detail'),

    # Membresías
    path('planes/', views.membership_plan_list, name='membership_plan_list'),
    path('planes/nuevo/', views.membership_plan_create, name='membership_plan_create'),
    path('planes/<int:pk>/editar/', views.membership_plan_edit, name='membership_plan_edit'),
    path('membresias/', views.membership_list, name='membership_list'),
    path('membresias/asignar/', views.membership_assign, name='membership_assign'),
    path('membresias/<int:pk>/cancelar/', views.membership_cancel, name='membership_cancel'),

    # Reservas
    path('reservas/', views.reservation_list, name='reservation_list'),
    path('reservas/<int:pk>/confirmar/', views.reservation_confirm, name='reservation_confirm'),
    path('reservas/<int:pk>/cancelar/', views.reservation_cancel, name='reservation_cancel'),

    # Pagos
    path('pagos/', views.payment_list, name='payment_list'),
    path('pagos/registrar/', views.payment_register, name='payment_register'),
    path('pagos/<int:pk>/aprobar/', views.payment_approve, name='payment_approve'),

    # Configuración
    path('configuracion/', views.config, name='config'),
]
