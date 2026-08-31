from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class DoctorProfile(models.Model):
    DAYS = [
        ('MON', 'Monday'), ('TUE', 'Tuesday'), ('WED', 'Wednesday'),
        ('THU', 'Thursday'), ('FRI', 'Friday'), ('SAT', 'Saturday'), ('SUN', 'Sunday'),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name='doctor_profile')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL,
                                    null=True, related_name='doctors')
    specialization = models.CharField(max_length=150)
    qualification = models.CharField(max_length=150, blank=True)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    experience_years = models.PositiveIntegerField(default=0)
    available_days = models.CharField(
        max_length=100, blank=True,
        help_text="Comma-separated day codes, e.g. MON,WED,FRI"
    )
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username} ({self.specialization})"


class PatientProfile(models.Model):
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]
    BLOOD_GROUPS = [('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
                     ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name='patient_profile')
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    address = models.TextField(blank=True)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUPS, blank=True)
    emergency_contact = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                 related_name='appointments')
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE,
                                related_name='appointments')
    date = models.DateField()
    time = models.TimeField()
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                    null=True, related_name='booked_appointments')

    class Meta:
        ordering = ['-date', '-time']
        constraints = [
            # DB-level guarantee: a doctor cannot be double-booked for the same slot.
            models.UniqueConstraint(
                fields=['doctor', 'date', 'time'],
                condition=~models.Q(status='CANCELLED'),
                name='unique_active_doctor_slot'
            )
        ]

    def clean(self):
        # Application-level conflict check (gives a friendly form error
        # before the DB constraint would raise an IntegrityError).
        conflict = Appointment.objects.filter(
            doctor=self.doctor, date=self.date, time=self.time
        ).exclude(status='CANCELLED').exclude(pk=self.pk)
        if conflict.exists():
            raise ValidationError("This doctor already has an appointment at that date/time.")
        if self.date < timezone.localdate():
            raise ValidationError("Cannot book an appointment in the past.")

    def __str__(self):
        return f"{self.patient} -> {self.doctor} on {self.date} {self.time}"


class Prescription(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE,
                                        related_name='prescription')
    diagnosis = models.TextField()
    medicines = models.TextField(help_text="One medicine + dosage per line")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prescription for {self.appointment.patient}"


class Bill(models.Model):
    STATUS_CHOICES = [('UNPAID', 'Unpaid'), ('PAID', 'Paid')]

    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE,
                                        related_name='bill')
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    additional_charges = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=8, decimal_places=2, editable=False, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='UNPAID')
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        self.total_amount = (self.consultation_fee or 0) + (self.additional_charges or 0)
        if self.status == 'PAID' and not self.paid_at:
            self.paid_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Bill #{self.pk} - {self.appointment.patient} - {self.status}"
