from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Department, DoctorProfile, PatientProfile

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with demo departments, doctors, receptionist and patients."

    def handle(self, *args, **options):
        # Departments
        dept_names = ["Cardiology", "Orthopedics", "Pediatrics", "General Medicine", "Dermatology"]
        depts = {}
        for name in dept_names:
            d, _ = Department.objects.get_or_create(name=name)
            depts[name] = d
        self.stdout.write(self.style.SUCCESS(f"Departments: {len(depts)} ready."))

        # Admin
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin', email='admin@medicare.local', password='admin12345',
                first_name='Hospital', last_name='Admin'
            )
            admin.role = User.Role.ADMIN
            admin.save()
            self.stdout.write(self.style.SUCCESS("Superuser 'admin' / password 'admin12345' created."))

        # Doctors
        doctors_data = [
            ('drjohn', 'John', 'Smith', 'Cardiology', 'Cardiologist', 800),
            ('drpriya', 'Priya', 'Nair', 'Pediatrics', 'Pediatrician', 500),
            ('drkhan', 'Amir', 'Khan', 'Orthopedics', 'Orthopedic Surgeon', 900),
        ]
        for username, fname, lname, dept, spec, fee in doctors_data:
            if not User.objects.filter(username=username).exists():
                u = User.objects.create_user(
                    username=username, password='doctor12345', first_name=fname, last_name=lname,
                    email=f'{username}@medicare.local', role=User.Role.DOCTOR, phone='9999999999'
                )
                DoctorProfile.objects.create(
                    user=u, department=depts[dept], specialization=spec,
                    qualification='MBBS, MD', consultation_fee=fee, experience_years=10,
                    available_days='MON,TUE,WED,THU,FRI'
                )
        self.stdout.write(self.style.SUCCESS("Sample doctors created (password: doctor12345)."))

        # Receptionist
        if not User.objects.filter(username='reception1').exists():
            User.objects.create_user(
                username='reception1', password='reception12345', first_name='Anita',
                last_name='Rao', email='reception1@medicare.local', role=User.Role.RECEPTIONIST,
                phone='8888888888'
            )
        self.stdout.write(self.style.SUCCESS("Receptionist created: reception1 / reception12345"))

        # Patient
        if not User.objects.filter(username='patient1').exists():
            p = User.objects.create_user(
                username='patient1', password='patient12345', first_name='Rahul',
                last_name='Verma', email='patient1@medicare.local', role=User.Role.PATIENT,
                phone='7777777777'
            )
            PatientProfile.objects.create(user=p, blood_group='O+', gender='M')
        self.stdout.write(self.style.SUCCESS("Patient created: patient1 / patient12345"))

        self.stdout.write(self.style.SUCCESS("\nDemo data seeding complete!"))
