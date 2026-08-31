from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import PatientSignUpForm
from core.models import PatientProfile


def signup_view(request):
    """Public signup -- always registers a Patient account."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = PatientSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            PatientProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, "Account created successfully. Welcome!")
            return redirect('dashboard')
    else:
        form = PatientSignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def dashboard_router(request):
    """Send the logged-in user to the dashboard for their role."""
    role = request.user.role
    if role == 'ADMIN':
        return redirect('admin_dashboard')
    elif role == 'DOCTOR':
        return redirect('doctor_dashboard')
    elif role == 'RECEPTIONIST':
        return redirect('receptionist_dashboard')
    else:
        return redirect('patient_dashboard')
