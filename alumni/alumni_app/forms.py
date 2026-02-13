from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import (
    Alumni, 
    Student, 
    Organization, 
    MasterAcademicYear, 
    MasterClass, 
    MasterSection, 
    FormConfiguration
)

# --- 1. ALUMNI FORM ---
class AlumniForm(forms.ModelForm):
    STATUS_CHOICES = [
        ('', 'Select Status'),
        ('Working', 'Working'),
        ('Job Seeking', 'Job Seeking'),
        ('Higher Studies', 'Higher Studies'),
        ('Business', 'Business'),
        ('Other', 'Other')
    ]
    status_dropdown = forms.ChoiceField(
        choices=STATUS_CHOICES, 
        required=False, 
        widget=forms.Select(attrs={'class': 'form-control', 'onchange': 'toggleOtherField(this)'})
    )

    class Meta:
        model = Alumni
        fields = [
            'student_name', 'email_id', 'mobile_number', 'aadhar_number', 
            'organization', 'academic_year', 'academic_class', 'section', 
            'passing_year', 'leaving_reason','current_location', 'current_status', 'comment'
        ]
        widgets = {
            'leaving_reason': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Completed 12th / Discontinued'}),
            'comment': forms.Textarea(attrs={'rows': 3}),
            'current_status': forms.TextInput(attrs={'class': 'form-control', 'style': 'display:none;', 'placeholder': 'Please specify details...'}),
        }

    def __init__(self, *args, **kwargs):
        super(AlumniForm, self).__init__(*args, **kwargs)
        
        for field in self.fields:
            if field != 'status_dropdown':
                self.fields[field].widget.attrs.update({'class': 'form-control'})

        # Filter Organization to only those used in active FormConfigurations
        active_config_org_ids = FormConfiguration.objects.filter(is_active=True).values_list('organization', flat=True).distinct()
        self.fields['organization'].queryset = Organization.objects.filter(id__in=active_config_org_ids, is_active=True)

        # Default querysets to none for public facing dropdown logic
        self.fields['academic_year'].queryset = MasterAcademicYear.objects.none()
        self.fields['academic_class'].queryset = MasterClass.objects.none()
        self.fields['section'].queryset = MasterSection.objects.none()

        # Fix for validation and editing: allow active records if data is posted or instance exists
        if 'organization' in self.data or self.instance.pk:
            self.fields['academic_year'].queryset = MasterAcademicYear.objects.filter(is_active=True)
            self.fields['academic_class'].queryset = MasterClass.objects.filter(is_active=True)
            self.fields['section'].queryset = MasterSection.objects.filter(is_active=True)


# --- 2. STUDENT FORM ---
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'student_name', 'email_id', 'mobile_number', 'roll_number', 'aadhar_number',
            'organization', 'academic_year', 'academic_class', 'section'
        ]

    def __init__(self, *args, **kwargs):
        super(StudentForm, self).__init__(*args, **kwargs)
        
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

        # Filter Organization (Always Active Only)
        active_orgs = FormConfiguration.objects.filter(is_active=True).values_list('organization', flat=True).distinct()
        self.fields['organization'].queryset = Organization.objects.filter(id__in=active_orgs, is_active=True)

        # Default querysets to none for dependent dropdown logic
        self.fields['academic_year'].queryset = MasterAcademicYear.objects.none()
        self.fields['academic_class'].queryset = MasterClass.objects.none()
        self.fields['section'].queryset = MasterSection.objects.none()

        # Fix for Editing/Adding: load full active querysets if editing or if data is submitted
        if 'organization' in self.data or self.instance.pk:
            self.fields['academic_year'].queryset = MasterAcademicYear.objects.filter(is_active=True)
            self.fields['academic_class'].queryset = MasterClass.objects.filter(is_active=True)
            self.fields['section'].queryset = MasterSection.objects.filter(is_active=True)


# --- 3. CSV IMPORT FORM ---
class CSVImportForm(forms.Form):
    csv_file = forms.FileField(
        label="Upload Student Data (CSV)",
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )


# --- 4. LOGIN FORM ---
class CustomLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super(CustomLoginForm, self).__init__(*args, **kwargs)
        self.error_messages['invalid_login'] = 'Invalid credentials'