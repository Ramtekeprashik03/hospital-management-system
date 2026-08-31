from django.urls import path
from . import views

urlpatterns = [
    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('departments/', views.department_list, name='department_list'),
    path('staff/create/', views.staff_create, name='staff_create'),
    path('staff/', views.staff_list, name='staff_list'),
    path('doctor-profile/<int:pk>/edit/', views.doctor_profile_edit, name='doctor_profile_edit'),
    path('patients/', views.patient_list, name='patient_list'),

    # Doctor
    path('doctor-dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('appointment/<int:pk>/doctor-view/', views.appointment_detail_doctor,
         name='appointment_detail_doctor'),
    path('appointment/<int:pk>/complete/', views.mark_completed, name='mark_completed'),
    path('appointment/<int:pk>/prescription/', views.prescription_create,
         name='prescription_create'),

    # Receptionist
    path('receptionist-dashboard/', views.receptionist_dashboard, name='receptionist_dashboard'),
    path('book-for-patient/', views.book_appointment_for_patient,
         name='book_appointment_for_patient'),
    path('appointment/<int:pk>/bill/', views.bill_create, name='bill_create'),
    path('appointments/', views.appointment_list_all, name='appointment_list_all'),

    # Patient
    path('patient-dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('book-appointment/', views.book_appointment_self, name='book_appointment_self'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),

    # Shared
    path('appointment/<int:pk>/cancel/', views.cancel_appointment, name='cancel_appointment'),
]
