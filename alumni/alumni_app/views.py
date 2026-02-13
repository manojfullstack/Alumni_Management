from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db import transaction
import csv
import io

from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser

# --- IMPORTS ---
from .forms import AlumniForm, StudentForm, CSVImportForm
from .models import (
    FormConfiguration, 
    MasterAcademicYear, 
    MasterClass, 
    MasterSection, 
    Alumni, 
    Student, 
    Organization 
)
from .serializers import (
    AlumniSerializer, 
    OrganizationSerializer, 
    AcademicYearSerializer, 
    ClassSerializer, 
    SectionSerializer, 
    FormConfigSerializer,
    StudentSerializer
)

# ==========================================
# PART 1: PUBLIC PAGES
# ==========================================

def landing_page(request):
    return render(request, 'landing.html')

def alumni_form_view(request):
    if request.method == 'POST':
        form = AlumniForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Details submitted successfully!")
            return redirect('landing_page')
    else:
        form = AlumniForm()
    return render(request, 'form_page.html', {'form': form})

# --- Student Registration (Public) ---
def student_registration(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student registered successfully!")
            return redirect('landing_page')
    else:
        form = StudentForm()
    return render(request, 'student_register.html', {'form': form})

def load_options(request):
    options = []
    org_id = request.GET.get('organization')
    year_id = request.GET.get('academic_year')
    class_id = request.GET.get('academic_class')

    if org_id:
        valid_year_ids = FormConfiguration.objects.filter(organization_id=org_id, is_active=True).values_list('academic_year', flat=True).distinct()
        options = MasterAcademicYear.objects.filter(id__in=valid_year_ids, is_active=True)
    elif year_id:
        valid_class_ids = FormConfiguration.objects.filter(academic_year_id=year_id, is_active=True).values_list('academic_class', flat=True).distinct()
        options = MasterClass.objects.filter(id__in=valid_class_ids, is_active=True)
    elif class_id:
        valid_section_ids = FormConfiguration.objects.filter(academic_class_id=class_id, is_active=True).values_list('section', flat=True).distinct()
        options = MasterSection.objects.filter(id__in=valid_section_ids, is_active=True)

    return render(request, 'dropdown_options.html', {'options': options})


# ==========================================
# PART 2: ADMIN API (ViewSets)
# ==========================================

class ActiveFilterMixin:
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get('active_only'):
            queryset = queryset.filter(is_active=True)
        return queryset

class AlumniViewSet(viewsets.ModelViewSet):
    queryset = Alumni.objects.all().order_by('-id')
    serializer_class = AlumniSerializer
    permission_classes = [IsAdminUser]

class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all().order_by('-id')
    serializer_class = StudentSerializer
    permission_classes = [IsAdminUser]

class OrganizationViewSet(ActiveFilterMixin, viewsets.ModelViewSet):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [IsAdminUser]

class AcademicYearViewSet(ActiveFilterMixin, viewsets.ModelViewSet):
    queryset = MasterAcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        org_id = self.request.query_params.get('organization')
        if org_id:
            valid_ids = FormConfiguration.objects.filter(organization_id=org_id, is_active=True).values_list('academic_year', flat=True)
            return queryset.filter(id__in=valid_ids)
        return queryset

class ClassViewSet(ActiveFilterMixin, viewsets.ModelViewSet):
    queryset = MasterClass.objects.all()
    serializer_class = ClassSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        year_id = self.request.query_params.get('academic_year')
        if year_id:
            valid_ids = FormConfiguration.objects.filter(academic_year_id=year_id, is_active=True).values_list('academic_class', flat=True)
            return queryset.filter(id__in=valid_ids)
        return queryset

class SectionViewSet(ActiveFilterMixin, viewsets.ModelViewSet):
    queryset = MasterSection.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        class_id = self.request.query_params.get('academic_class')
        if class_id:
            valid_ids = FormConfiguration.objects.filter(academic_class_id=class_id, is_active=True).values_list('section', flat=True)
            return queryset.filter(id__in=valid_ids)
        return queryset

class FormConfigViewSet(viewsets.ModelViewSet):
    queryset = FormConfiguration.objects.all()
    serializer_class = FormConfigSerializer
    permission_classes = [IsAdminUser]


# ==========================================
# PART 3: ADMIN FUNCTION VIEWS (Import/Move/Add/Edit)
# ==========================================

def admin_login_view(request):
    return render(request, 'custom_admin/login.html')

def admin_dashboard_view(request):
    return render(request, 'custom_admin/dashboard.html')

def admin_student_list(request):
    # Fetch all students ordered by newest first (using ID as proxy for time if created_at missing)
    students = Student.objects.all().order_by('-id')
    return render(request, 'admin/student_list.html', {'students': students})

# --- STUDENT: ADD ---
def student_add(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student added successfully!")
            return redirect('admin_student_list')
    else:
        form = StudentForm()
    # We reuse the edit template
    return render(request, 'admin/student_edit.html', {'form': form, 'title': 'Add New Student'})

# --- STUDENT: EDIT ---
def student_edit(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student details updated successfully.")
            return redirect('admin_student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'admin/student_edit.html', {'form': form, 'student': student})

# --- STUDENT: BULK IMPORT ---
def bulk_import_students(request):
    if request.method == 'POST':
        form = CSVImportForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']
            if not csv_file.name.endswith('.csv'):
                messages.error(request, 'Please upload a valid CSV file.')
                return redirect('admin_dashboard_view')

            try:
                data_set = csv_file.read().decode('UTF-8')
                io_string = io.StringIO(data_set)
                next(io_string) # Skip Header

                success_count = 0
                errors = []

                for index, row in enumerate(csv.reader(io_string, delimiter=',', quotechar="|")):
                    try:
                        # Expected CSV Order: 
                        # Name(0), Email(1), Mobile(2), RollNo(3), Aadhar(4), OrgName(5), Year(6), Class(7), Section(8)
                        
                        org = Organization.objects.get(name__iexact=row[5])
                        year = MasterAcademicYear.objects.get(name__iexact=row[6])
                        cls = MasterClass.objects.get(name__iexact=row[7])
                        sec = MasterSection.objects.get(name__iexact=row[8])

                        Student.objects.create(
                            student_name=row[0],
                            email_id=row[1],
                            mobile_number=row[2],
                            roll_number=row[3],
                            aadhar_number=row[4],
                            organization=org,
                            academic_year=year,
                            academic_class=cls,
                            section=sec
                        )
                        success_count += 1
                    except Exception as e:
                        errors.append(f"Row {index + 2}: {str(e)}")

                if errors:
                    messages.warning(request, f"Imported {success_count} students. Errors: {'; '.join(errors[:5])}...")
                else:
                    messages.success(request, f"Successfully imported {success_count} students!")

            except Exception as e:
                messages.error(request, f"Critical Error: {str(e)}")
            
            return redirect('admin_student_list')
    
    return render(request, 'admin/import_students.html', {'form': CSVImportForm()})

# --- STUDENT: MOVE TO ALUMNI (UPDATED) ---
def move_student_to_alumni(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    
    if request.method == 'POST':
        # 1. Capture the manual text inputs from the confirmation form
        reason = request.POST.get('leaving_reason')
        completed_till = request.POST.get('completed_class')

        with transaction.atomic():
            # 2. Create the Alumni record with the new fields
            Alumni.objects.create(
                student_name=student.student_name,
                email_id=student.email_id,
                mobile_number=student.mobile_number,
                aadhar_number=student.aadhar_number,
                organization=student.organization,
                academic_year=student.academic_year,
                academic_class=student.academic_class,
                section=student.section,
                
                # New Text Fields
                leaving_reason=reason,
                completed_class=completed_till,
                
                current_status="Alumni", # Default Status
                comment=f"Promoted from Student DB. Reason: {reason}"
            )
            # 3. Delete the student from the current list
            student.delete()

        messages.success(request, f"{student.student_name} moved to Alumni successfully.")
        return redirect('admin_student_list')
    
    # GET Request: Show the confirmation page with text inputs
    return render(request, 'admin/move_confirm.html', {'student': student})