from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Sum, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from accounts.forms import StaffCreationForm
from accounts.models import User
from .decorators import role_required
from .forms import (AppointmentForm, PrescriptionForm, BillForm,
                     DepartmentForm, DoctorProfileForm, PatientProfileForm)
from .models import Appointment, DoctorProfile, PatientProfile, Department, Prescription, Bill


# ---------------------------------------------------------------------------
# ADMIN
# ---------------------------------------------------------------------------

@role_required('ADMIN')
def admin_dashboard(request):
    today = timezone.localdate()
    stats = {
        'total_doctors': DoctorProfile.objects.count(),
        'total_patients': PatientProfile.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'today_appointments': Appointment.objects.filter(date=today).count(),
        'total_revenue': Bill.objects.filter(status='PAID').aggregate(
            s=Sum('total_amount'))['s'] or 0,
        'pending_bills': Bill.objects.filter(status='UNPAID').count(),
    }
    dept_load = Department.objects.annotate(doctor_count=Count('doctors'))
    recent_appointments = Appointment.objects.select_related(
        'patient__user', 'doctor__user').order_by('-created_at')[:10]
    return render(request, 'core/admin_dashboard.html', {
        'stats': stats, 'dept_load': dept_load,
        'recent_appointments': recent_appointments,
    })


@role_required('ADMIN')
def department_list(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Department added.")
            return redirect('department_list')
    else:
        form = DepartmentForm()
    departments = Department.objects.annotate(doctor_count=Count('doctors'))
    return render(request, 'core/department_list.html', {'departments': departments, 'form': form})


@role_required('ADMIN')
def staff_create(request):
    if request.method == 'POST':
        form = StaffCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == User.Role.DOCTOR:
                DoctorProfile.objects.create(
                    user=user, specialization="General", consultation_fee=0
                )
                messages.success(request, f"Doctor account created for {user.get_full_name()}. "
                                           f"Edit their profile to set department/fee.")
            else:
                messages.success(request, f"Receptionist account created for {user.get_full_name()}.")
            return redirect('staff_list')
    else:
        form = StaffCreationForm()
    return render(request, 'core/staff_create.html', {'form': form})


@role_required('ADMIN')
def staff_list(request):
    doctors = DoctorProfile.objects.select_related('user', 'department')
    receptionists = User.objects.filter(role='RECEPTIONIST')
    return render(request, 'core/staff_list.html', {
        'doctors': doctors, 'receptionists': receptionists,
    })


@role_required('ADMIN')
def doctor_profile_edit(request, pk):
    doctor = get_object_or_404(DoctorProfile, pk=pk)
    if request.method == 'POST':
        form = DoctorProfileForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, "Doctor profile updated.")
            return redirect('staff_list')
    else:
        form = DoctorProfileForm(instance=doctor)
    return render(request, 'core/doctor_profile_edit.html', {'form': form, 'doctor': doctor})


@role_required('ADMIN')
def patient_list(request):
    patients = PatientProfile.objects.select_related('user')
    return render(request, 'core/patient_list.html', {'patients': patients})


# ---------------------------------------------------------------------------
# DOCTOR
# ---------------------------------------------------------------------------

@role_required('DOCTOR')
def doctor_dashboard(request):
    doctor = get_object_or_404(DoctorProfile, user=request.user)
    today = timezone.localdate()
    todays_appts = Appointment.objects.filter(
        doctor=doctor, date=today).exclude(status='CANCELLED').select_related('patient__user')
    upcoming = Appointment.objects.filter(
        doctor=doctor, date__gt=today).exclude(status='CANCELLED').select_related('patient__user')
    return render(request, 'core/doctor_dashboard.html', {
        'doctor': doctor, 'todays_appts': todays_appts, 'upcoming': upcoming,
    })


@role_required('DOCTOR')
def appointment_detail_doctor(request, pk):
    doctor = get_object_or_404(DoctorProfile, user=request.user)
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    prescription = getattr(appointment, 'prescription', None)
    return render(request, 'core/appointment_detail_doctor.html', {
        'appointment': appointment, 'prescription': prescription,
    })


@role_required('DOCTOR')
def mark_completed(request, pk):
    doctor = get_object_or_404(DoctorProfile, user=request.user)
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    appointment.status = 'COMPLETED'
    appointment.save()
    messages.success(request, "Appointment marked as completed.")
    return redirect('appointment_detail_doctor', pk=pk)


@role_required('DOCTOR')
def prescription_create(request, pk):
    doctor = get_object_or_404(DoctorProfile, user=request.user)
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    instance = getattr(appointment, 'prescription', None)
    if request.method == 'POST':
        form = PrescriptionForm(request.POST, instance=instance)
        if form.is_valid():
            presc = form.save(commit=False)
            presc.appointment = appointment
            presc.save()
            messages.success(request, "Prescription saved.")
            return redirect('appointment_detail_doctor', pk=pk)
    else:
        form = PrescriptionForm(instance=instance)
    return render(request, 'core/prescription_form.html', {'form': form, 'appointment': appointment})


# ---------------------------------------------------------------------------
# RECEPTIONIST
# ---------------------------------------------------------------------------

@role_required('RECEPTIONIST')
def receptionist_dashboard(request):
    today = timezone.localdate()
    todays_appts = Appointment.objects.filter(date=today).exclude(
        status='CANCELLED').select_related('patient__user', 'doctor__user')
    unpaid_bills = Bill.objects.filter(status='UNPAID').select_related('appointment__patient__user')
    return render(request, 'core/receptionist_dashboard.html', {
        'todays_appts': todays_appts, 'unpaid_bills': unpaid_bills,
    })


@role_required('RECEPTIONIST')
def book_appointment_for_patient(request):
    patients = PatientProfile.objects.select_related('user')
    if request.method == 'POST':
        patient_id = request.POST.get('patient')
        patient = get_object_or_404(PatientProfile, pk=patient_id)
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appt = form.save(commit=False)
            appt.patient = patient
            appt.status = 'CONFIRMED'
            appt.created_by = request.user
            appt.save()
            messages.success(request, "Appointment booked for patient.")
            return redirect('receptionist_dashboard')
    else:
        form = AppointmentForm()
    return render(request, 'core/book_appointment_reception.html', {
        'form': form, 'patients': patients,
    })


@role_required('RECEPTIONIST')
def bill_create(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    instance = getattr(appointment, 'bill', None)
    if request.method == 'POST':
        form = BillForm(request.POST, instance=instance)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.appointment = appointment
            bill.save()
            messages.success(request, "Bill saved.")
            return redirect('receptionist_dashboard')
    else:
        initial = {'consultation_fee': appointment.doctor.consultation_fee}
        form = BillForm(instance=instance, initial=initial if not instance else None)
    return render(request, 'core/bill_form.html', {'form': form, 'appointment': appointment})


@role_required('RECEPTIONIST', 'ADMIN')
def appointment_list_all(request):
    appointments = Appointment.objects.select_related(
        'patient__user', 'doctor__user').order_by('-date', '-time')
    status_filter = request.GET.get('status')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    return render(request, 'core/appointment_list_all.html', {
        'appointments': appointments, 'status_filter': status_filter,
    })


# ---------------------------------------------------------------------------
# PATIENT
# ---------------------------------------------------------------------------

@role_required('PATIENT')
def patient_dashboard(request):
    patient = get_object_or_404(PatientProfile, user=request.user)
    appointments = Appointment.objects.filter(patient=patient).select_related('doctor__user')
    bills = Bill.objects.filter(appointment__patient=patient).select_related('appointment')
    return render(request, 'core/patient_dashboard.html', {
        'patient': patient, 'appointments': appointments, 'bills': bills,
    })


@role_required('PATIENT')
def book_appointment_self(request):
    patient = get_object_or_404(PatientProfile, user=request.user)
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appt = form.save(commit=False)
            appt.patient = patient
            appt.status = 'PENDING'
            appt.created_by = request.user
            appt.save()
            messages.success(request, "Appointment requested. You'll be notified once confirmed.")
            return redirect('patient_dashboard')
    else:
        form = AppointmentForm()
    return render(request, 'core/book_appointment_self.html', {'form': form})


@role_required('PATIENT')
def profile_edit(request):
    patient = get_object_or_404(PatientProfile, user=request.user)
    if request.method == 'POST':
        form = PatientProfileForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect('patient_dashboard')
    else:
        form = PatientProfileForm(instance=patient)
    return render(request, 'core/profile_edit.html', {'form': form})


@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    user = request.user
    allowed = (
        (user.role == 'PATIENT' and appointment.patient.user == user) or
        user.role in ('ADMIN', 'RECEPTIONIST')
    )
    if not allowed:
        raise PermissionDenied
    appointment.status = 'CANCELLED'
    appointment.save()
    messages.info(request, "Appointment cancelled.")
    return redirect('dashboard')
