from django.db import models

# --- SECTION 1: MASTER DATA (Existing - No Changes) ---

class Organization(models.Model):
    name = models.CharField(max_length=100, unique=True) 
    is_active = models.BooleanField(default=True, verbose_name="Active?")
    def __str__(self): return self.name

class MasterAcademicYear(models.Model):
    name = models.CharField(max_length=20, unique=True) 
    is_active = models.BooleanField(default=True, verbose_name="Active?")
    def __str__(self): return self.name

class MasterClass(models.Model):
    name = models.CharField(max_length=50, unique=True) 
    is_active = models.BooleanField(default=True, verbose_name="Active?")
    def __str__(self): return self.name

class MasterSection(models.Model):
    name = models.CharField(max_length=10, unique=True) 
    is_active = models.BooleanField(default=True, verbose_name="Active?")
    
    def save(self, *args, **kwargs):
        if self.name:
            self.name = self.name.upper()
        super(MasterSection, self).save(*args, **kwargs)

    def __str__(self): return self.name

# --- SECTION 2: FORM CONFIGURATION (Existing - No Changes) ---

class FormConfiguration(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    academic_year = models.ForeignKey(MasterAcademicYear, on_delete=models.CASCADE)
    academic_class = models.ForeignKey(MasterClass, on_delete=models.CASCADE)
    section = models.ForeignKey(MasterSection, on_delete=models.CASCADE)
    
    is_active = models.BooleanField(default=True, verbose_name="Show on Website?")

    class Meta:
        unique_together = ('organization', 'academic_year', 'academic_class', 'section')
        verbose_name = "Form Configuration"
        verbose_name_plural = "Form Configurations (Active/Inactive)"

    def __str__(self):
        status = "✅ Active" if self.is_active else "❌ Inactive"
        return f"{self.organization} | {self.academic_year} | {self.academic_class} | {self.section} ({status})"

# --- SECTION 3: ALUMNI DATA (Updated) ---

class Alumni(models.Model):
    student_name = models.CharField(max_length=100)
    email_id = models.EmailField()
    mobile_number = models.CharField(max_length=15)
    aadhar_number = models.CharField(max_length=12)
    
    # --- NEW FIELDS (Feature 1) ---
    passing_year = models.IntegerField(null=True, blank=True)
    current_location = models.CharField(max_length=100, null=True, blank=True)
    current_status = models.CharField(max_length=100, null=True, blank=True) # "Working", "Student", or custom text
    
    # --- NEW FIELDS (Feature 4: For Moved Students) ---
    leaving_reason = models.CharField(max_length=50, null=True, blank=True) # "Completed" or "Discontinued"
    completed_class = models.CharField(max_length=20, null=True, blank=True) # e.g. "10th", "12th"

    # Foreign Keys
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True)
    academic_year = models.ForeignKey(MasterAcademicYear, on_delete=models.SET_NULL, null=True)
    academic_class = models.ForeignKey(MasterClass, on_delete=models.SET_NULL, null=True)
    section = models.ForeignKey(MasterSection, on_delete=models.SET_NULL, null=True)
    leaving_reason = models.CharField(max_length=255, blank=True, null=True, help_text="e.g. Discontinued, Completed 12th, Transferred")
    
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.student_name

# --- SECTION 4: STUDENT DATA (New Feature 2) ---

class Student(models.Model):
    # Basic Details
    student_name = models.CharField(max_length=100)
    email_id = models.EmailField(unique=True) # Ensure unique emails for students
    mobile_number = models.CharField(max_length=15)
    roll_number = models.CharField(max_length=20, unique=True) # Unique Roll No
    aadhar_number = models.CharField(max_length=12, null=True, blank=True)

    # Links to Master Data (Important for consistency!)
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True)
    academic_year = models.ForeignKey(MasterAcademicYear, on_delete=models.SET_NULL, null=True)
    academic_class = models.ForeignKey(MasterClass, on_delete=models.SET_NULL, null=True)
    section = models.ForeignKey(MasterSection, on_delete=models.SET_NULL, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_name} ({self.roll_number})"