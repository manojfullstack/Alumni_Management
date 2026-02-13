# from django.contrib import admin

# admin.site.site_header = "Alumni Management System"
# admin.site.site_title = "Alumni Admin"
# admin.site.index_title = "Admin Dashboard"

# from .models import (
#     Organization, MasterAcademicYear, MasterClass, MasterSection, 
#     FormConfiguration, Alumni
# )

# #  SECTION 1: MASTER DATA MANAGEMENT
# @admin.register(Organization)
# class OrganizationAdmin(admin.ModelAdmin):
#     list_display = ('name',)

# @admin.register(MasterAcademicYear)
# class YearAdmin(admin.ModelAdmin):
#     list_display = ('name',)

# @admin.register(MasterClass)
# class ClassAdmin(admin.ModelAdmin):
#     list_display = ('name',)

# @admin.register(MasterSection)
# class SectionAdmin(admin.ModelAdmin):
#     list_display = ('name',)

# # SECTION 2: FORM CONFIGURATION
# @admin.register(FormConfiguration)
# class FormConfigAdmin(admin.ModelAdmin):
#     # This list shows you exactly what is enabled on the website
#     list_display = ('organization', 'academic_year', 'academic_class', 'section', 'is_active')
    
#     # Allows you to toggle Active/Inactive directly from the list view
#     list_editable = ('is_active',)
    
#     # Filters to help you find specific configurations quickly
#     list_filter = ('organization', 'academic_year', 'is_active')
    
#     # Order by Organization so it looks neat
#     ordering = ('organization', 'academic_year')

# # ALUMNI DATA
# @admin.register(Alumni)
# class AlumniAdmin(admin.ModelAdmin):
#     list_display = ('student_name', 'organization', 'academic_class', 'mobile_number')




# from .forms import CustomLoginForm  # Import the new form

# # Tell Django Admin to use YOUR form instead of the default one
# admin.site.login_form = CustomLoginForm

# # order of dashboard

# def get_app_list(request, app_label=None):
    
#     # 1. Get the original list of apps from Django
#     app_dict = admin.site._build_app_dict(request, app_label)
    
#     # 2. Sort the apps alphabetically (Standard Django behavior)
#     app_list = sorted(app_dict.values(), key=lambda x: x['name'].lower())

#     # 3. Custom Sort for your specific app
#     for app in app_list:
#         if app['app_label'] == 'alumni_app':
#             # LIST MODELS IN THE EXACT ORDER YOU WANT
#             desired_order = [
#                 'FormConfiguration',
#                 'Alumni',
#                 'Organization',
#                 'MasterAcademicYear',
#                 'MasterClass',
#                 'MasterSection'
#             ]
            
#             # This logic re-sorts the models based on the list above
#             app['models'].sort(
#                 key=lambda x: desired_order.index(x['object_name']) 
#                 if x['object_name'] in desired_order else 99
#             )
            
#     return app_list

# # 4. Apply this new logic to the Admin Site
# admin.site.get_app_list = get_app_list 

from django.contrib import admin
from .models import (
    Organization, MasterAcademicYear, MasterClass, MasterSection, 
    FormConfiguration, Alumni
)
from .forms import CustomLoginForm  # Import the new form

# --- SITE HEADER CONFIGURATION ---
admin.site.site_header = "Alumni Management System"
admin.site.site_title = "Alumni Admin"
admin.site.index_title = "Admin Dashboard"

# Tell Django Admin to use YOUR form instead of the default one
admin.site.login_form = CustomLoginForm

# --- SECTION 1: MASTER DATA MANAGEMENT ---
@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(MasterAcademicYear)
class YearAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(MasterClass)
class ClassAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(MasterSection)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('name',)

# --- SECTION 2: FORM CONFIGURATION (SMART VERSION) ---
@admin.register(FormConfiguration)
class FormConfigAdmin(admin.ModelAdmin):
    # This list shows you exactly what is enabled on the website
    list_display = ('organization', 'academic_year', 'academic_class', 'section', 'is_active')
    
    # Allows you to toggle Active/Inactive directly from the list view
    list_editable = ('is_active',)
    
    # Filters to help you find specific configurations quickly
    list_filter = ('organization', 'academic_year', 'is_active')
    
    # Order by Organization so it looks neat
    ordering = ('organization', 'academic_year')

    # 1. Lock Organization ONLY (User cannot change school, but can change year/class)
    def get_readonly_fields(self, request, obj=None):
        if obj:  # If we are editing an existing row (obj exists)
            return ['organization']
        return [] # If adding a NEW row, nothing is locked

    # 2. Filter Dropdowns based on the Organization
    def get_form(self, request, obj=None, **kwargs):
        # Get the standard form first
        form = super().get_form(request, obj, **kwargs)
        
        # We only apply filters if we are EDITING an existing object
        if obj:
            # Step A: Find the Organization of the row we are editing
            current_org = obj.organization
            
            # Step B: Find all IDs used by this Organization in ANY configuration
            # This looks at the FormConfiguration table and grabs all years linked to "Smart Start"
            used_year_ids = FormConfiguration.objects.filter(organization=current_org).values_list('academic_year', flat=True)
            used_class_ids = FormConfiguration.objects.filter(organization=current_org).values_list('academic_class', flat=True)
            used_section_ids = FormConfiguration.objects.filter(organization=current_org).values_list('section', flat=True)
            
            # Step C: Update the dropdowns to show ONLY those IDs
            # We use .distinct() to remove duplicates
            form.base_fields['academic_year'].queryset = MasterAcademicYear.objects.filter(id__in=used_year_ids).distinct()
            form.base_fields['academic_class'].queryset = MasterClass.objects.filter(id__in=used_class_ids).distinct()
            form.base_fields['section'].queryset = MasterSection.objects.filter(id__in=used_section_ids).distinct()
            
        return form

# --- ALUMNI DATA ---
@admin.register(Alumni)
class AlumniAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'organization', 'academic_class', 'mobile_number')


# --- DASHBOARD ORDERING LOGIC ---
def get_app_list(request, app_label=None):
    
    # 1. Get the original list of apps from Django
    app_dict = admin.site._build_app_dict(request, app_label)
    
    # 2. Sort the apps alphabetically (Standard Django behavior)
    app_list = sorted(app_dict.values(), key=lambda x: x['name'].lower())

    # 3. Custom Sort for your specific app
    for app in app_list:
        if app['app_label'] == 'alumni_app':
            # LIST MODELS IN THE EXACT ORDER YOU WANT
            desired_order = [
                'FormConfiguration',
                'Alumni',
                'Organization',
                'MasterAcademicYear',
                'MasterClass',
                'MasterSection'
            ]
            
            # This logic re-sorts the models based on the list above
            app['models'].sort(
                key=lambda x: desired_order.index(x['object_name']) 
                if x['object_name'] in desired_order else 99
            )
            
    return app_list

# 4. Apply this new logic to the Admin Site
admin.site.get_app_list = get_app_list