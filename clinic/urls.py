from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('appointments/', views.appointments_list, name='appointments_list'),
    path('appointments/add/', views.appointment_add, name='appointment_add'),
    path('appointments/<int:pk>/edit/', views.appointment_edit, name='appointment_edit'),
    path('appointments/<int:pk>/delete/', views.appointment_delete, name='appointment_delete'),
    path('patients/', views.patients_list, name='patients_list'),
    path('doctors/', views.doctors_list, name='doctors_list'),
    path('api/appointments-by-month/', views.api_appointments_by_month, name='api_appointments_by_month'),
    path('api/appointments-by-status/', views.api_appointments_by_status, name='api_appointments_by_status'),
    path('api/search-patients/', views.api_search_patients, name='api_search_patients'),
]
