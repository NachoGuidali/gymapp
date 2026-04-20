from django.urls import path
from . import views

app_name = 'memberships'

urlpatterns = [
    path('', views.membership_list, name='list'),
    path('planes/', views.plan_list, name='plans'),
    path('nueva/', views.create_membership, name='create'),
]
