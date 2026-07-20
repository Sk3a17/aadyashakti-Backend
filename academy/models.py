from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True)

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_user_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_user_permissions_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )

class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    whatsapp_active = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    
    # Additional Personal Info
    dob = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=50, blank=True, null=True)
    photo_url = models.TextField(blank=True, null=True)
    emergency_contact = models.CharField(max_length=200, blank=True, null=True)
    
    # Course Details
    online_offline = models.CharField(max_length=20, default='Online')
    start_date = models.DateField(blank=True, null=True)
    
    # Health Info
    medical_conditions = models.TextField(blank=True, null=True)
    medications = models.TextField(blank=True, null=True)
    injuries = models.TextField(blank=True, null=True)
    yoga_experience = models.TextField(blank=True, null=True)
    goals = models.TextField(blank=True, null=True)
    
    # Declaration
    signature = models.CharField(max_length=200, blank=True, null=True)
    declaration_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class FacultyProfile(models.Model):
    # Brand Info
    website = models.CharField(max_length=200, blank=True, null=True)
    
    # Personal Info
    full_name = models.CharField(max_length=200)
    professional_title = models.CharField(max_length=200) # e.g. Yoga Instructor, Ayurvedic Doctor
    photo_url = models.TextField(blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    city_country = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    
    # Professional Qualifications
    degrees = models.TextField()
    certifications = models.TextField()
    registration_number = models.CharField(max_length=100, blank=True, null=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    
    # Areas of Expertise
    specializations = models.TextField()
    classes_treatments_offered = models.TextField()
    languages = models.CharField(max_length=200)
    
    # Profile for Website
    philosophy = models.TextField()
    bio = models.TextField()
    achievements = models.TextField(blank=True, null=True)
    workshops_media_links = models.TextField(blank=True, null=True)
    social_media_website = models.CharField(max_length=200, blank=True, null=True)
    
    # Media & Consent
    professional_photos_url = models.TextField(blank=True, null=True)
    intro_video_url = models.URLField(max_length=500, blank=True, null=True)
    consent_signature = models.CharField(max_length=200)
    consent_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.full_name} ({self.professional_title}) Intake"


class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration = models.CharField(max_length=100) # e.g. "3 Months"
    fees = models.DecimalField(max_digits=10, decimal_places=2)
    timings = models.CharField(max_length=200) # e.g. "Morning: 6-7 AM, Evening: 6-7 PM"
    language = models.CharField(max_length=100, default="English")
    syllabus = models.TextField() # Paragraph list of modules
    certificate_details = models.TextField() # e.g. "Digital Yoga Certification by Aadya Shakti"
    image_url = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return self.title

class Batch(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='batches')
    name = models.CharField(max_length=100) # e.g. "Morning Batch A"
    timings = models.CharField(max_length=100) # e.g. "06:00 AM - 07:00 AM"
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.course.title} - {self.name}"

class Enrollment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    batch = models.ForeignKey(Batch, on_delete=models.SET_NULL, null=True, blank=True)
    date_enrolled = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.student.user.username} enrolled in {self.course.title}"

class Payment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='payments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, unique=True)
    payment_method = models.CharField(max_length=50) # UPI, Card, Net Banking, Wallet
    status = models.CharField(max_length=50, default="SUCCESS") # SUCCESS, FAILED
    date_paid = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment of {self.amount} for {self.course.title} by {self.student.user.username}"

class ClassSchedule(models.Model):
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='schedules')
    title = models.CharField(max_length=200) # e.g. "Pranayama Session 5"
    youtube_live_url = models.URLField(max_length=500) # Unlisted youtube video URL
    scheduled_time = models.DateTimeField()
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} at {self.scheduled_time}"

class Attendance(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='attendances')
    class_schedule = models.ForeignKey(ClassSchedule, on_delete=models.CASCADE, related_name='attendances')
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="Present") # Present, Absent

    class Meta:
        unique_together = ('student', 'class_schedule')

    def __str__(self):
        return f"{self.student.user.username} - {self.class_schedule.title}: {self.status}"

class Certificate(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certificates')
    certificate_id = models.CharField(max_length=100, unique=True)
    issue_date = models.DateField(auto_now_add=True)
    pdf_url = models.CharField(max_length=500, blank=True, null=True) # Simulated PDF URL

    def __str__(self):
        return f"{self.student.user.username} Certificate for {self.course.title}"

class AutomationLog(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='automation_logs')
    message_type = models.CharField(max_length=100) # Welcome, Payment, Class Reminder, Certificate, Renewal
    channel = models.CharField(max_length=50) # WhatsApp, Email
    content = models.TextField()
    status = models.CharField(max_length=50, default="SENT") # SENT, PENDING
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.channel} {self.message_type} log for {self.student.user.username}"

class Note(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='notes')
    title = models.CharField(max_length=200)
    file_url = models.CharField(max_length=500) # PDF download link or note link
    date_uploaded = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.course.title})"

class Assignment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='assignments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField()
    due_date = models.DateField()
    status = models.CharField(max_length=50, default='PENDING') # PENDING, SUBMITTED, GRADED
    submission_url = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.title} for {self.student.user.username}"

class Banner(models.Model):
    image_url = models.TextField()
    title = models.CharField(max_length=200)
    tagline = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class GalleryImage(models.Model):
    image_url = models.TextField()
    caption = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.caption
