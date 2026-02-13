from rest_framework import serializers

# Import all your models
from .models import (
    Alumni, 
    Student, 
    MasterAcademicYear, 
    MasterClass, 
    MasterSection, 
    FormConfiguration, 
    Organization
)

# 1. Organization Serializer
class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = '__all__'

# 2. Academic Year Serializer
class AcademicYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = MasterAcademicYear
        fields = '__all__'

# 3. Master Class Serializer
class ClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = MasterClass
        fields = '__all__'

# 4. Master Section Serializer
class SectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MasterSection
        fields = '__all__'

# 5. Form Configuration Serializer
class FormConfigSerializer(serializers.ModelSerializer):
    # Read-Only fields to show Names in the Table
    org_name = serializers.ReadOnlyField(source='organization.name')
    year_name = serializers.ReadOnlyField(source='academic_year.name')
    class_name = serializers.ReadOnlyField(source='academic_class.name')
    section_name = serializers.ReadOnlyField(source='section.name')

    class Meta:
        model = FormConfiguration
        fields = [
            'id', 
            'organization', 'org_name', 
            'academic_year', 'year_name', 
            'academic_class', 'class_name', 
            'section', 'section_name', 
            'is_active'
        ]

# 6. Alumni Serializer (UPDATED)
class AlumniSerializer(serializers.ModelSerializer):
    # These ReadOnlyFields fetch the TEXT name (e.g. "2023-2024") for the Dashboard Table
    org_name = serializers.ReadOnlyField(source='organization.name')
    year_name = serializers.ReadOnlyField(source='academic_year.name')
    class_name = serializers.ReadOnlyField(source='academic_class.name')
    section_name = serializers.ReadOnlyField(source='section.name')

    class Meta:
        model = Alumni
        # Explicitly listing fields ensures both ID (for forms) and Name (for tables) are sent
        fields = [
            'id', 
            'student_name', 'email_id', 'mobile_number', 'aadhar_number',
            
            # ID Fields (For Forms/Editing) & Name Fields (For Display)
            'organization', 'org_name',
            'academic_year', 'year_name',
            'academic_class', 'class_name',
            'section', 'section_name',
            
            'leaving_reason', 'completed_class',
            'passing_year', 'current_location', 'current_status', 'comment'
        ]

# 7. Student Serializer (UPDATED)
class StudentSerializer(serializers.ModelSerializer):
    # Read-only fields so the dashboard table looks nice
    org_name = serializers.ReadOnlyField(source='organization.name')
    year_name = serializers.ReadOnlyField(source='academic_year.name')
    class_name = serializers.ReadOnlyField(source='academic_class.name')
    section_name = serializers.ReadOnlyField(source='section.name')

    class Meta:
        model = Student
        fields = [
            'id', 
            'student_name', 'email_id', 'mobile_number', 'roll_number', 'aadhar_number',
            'organization', 'org_name',
            'academic_year', 'year_name',
            'academic_class', 'class_name',
            'section', 'section_name',
            'created_at' # Assuming you have a created_at field, otherwise remove this
        ]