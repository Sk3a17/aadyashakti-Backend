from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import StudentProfile, Course, Batch, Enrollment, Payment, ClassSchedule, Attendance, Certificate, AutomationLog, FacultyProfile, Note, Assignment, Banner, GalleryImage

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password', 'role_name']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            password=validated_data['password']
        )
        return user

class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = StudentProfile
        fields = [
            'id', 'user', 'phone', 'address', 'whatsapp_active',
            'dob', 'gender', 'photo_url', 'emergency_contact',
            'online_offline', 'start_date', 'medical_conditions',
            'medications', 'injuries', 'yoga_experience', 'goals',
            'signature', 'declaration_date', 'is_active'
        ]

class FacultyProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacultyProfile
        fields = '__all__'

    def validate_bio(self, value):
        word_count = len(value.split())
        if word_count < 150 or word_count > 250:
            raise serializers.ValidationError(
                f"Bio must be between 150 and 250 words. Current count: {word_count} words."
            )
        return value


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'

class BatchSerializer(serializers.ModelSerializer):
    course_title = serializers.ReadOnlyField(source='course.title')

    class Meta:
        model = Batch
        fields = ['id', 'course', 'course_title', 'name', 'timings', 'is_active']

class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.ReadOnlyField(source='course.title')
    student_name = serializers.ReadOnlyField(source='student.user.username')
    batch_name = serializers.ReadOnlyField(source='batch.name')

    class Meta:
        model = Enrollment
        fields = ['id', 'student', 'student_name', 'course', 'course_title', 'batch', 'batch_name', 'date_enrolled', 'is_active']

class PaymentSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.user.username')
    course_title = serializers.ReadOnlyField(source='course.title')

    class Meta:
        model = Payment
        fields = ['id', 'student', 'student_name', 'course', 'course_title', 'amount', 'transaction_id', 'payment_method', 'status', 'date_paid']

class ClassScheduleSerializer(serializers.ModelSerializer):
    batch_name = serializers.ReadOnlyField(source='batch.name')
    course_title = serializers.ReadOnlyField(source='batch.course.title')

    class Meta:
        model = ClassSchedule
        fields = ['id', 'batch', 'batch_name', 'course_title', 'title', 'youtube_live_url', 'scheduled_time', 'is_completed']

class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.user.username')
    class_title = serializers.ReadOnlyField(source='class_schedule.title')

    class Meta:
        model = Attendance
        fields = ['id', 'student', 'student_name', 'class_schedule', 'class_title', 'timestamp', 'status']

class CertificateSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.user.username')
    course_title = serializers.ReadOnlyField(source='course.title')

    class Meta:
        model = Certificate
        fields = ['id', 'student', 'student_name', 'course', 'course_title', 'certificate_id', 'issue_date', 'pdf_url']

class AutomationLogSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.user.username')

    class Meta:
        model = AutomationLog
        fields = ['id', 'student', 'student_name', 'message_type', 'channel', 'content', 'status', 'timestamp']

class NoteSerializer(serializers.ModelSerializer):
    course_title = serializers.ReadOnlyField(source='course.title')

    class Meta:
        model = Note
        fields = ['id', 'course', 'course_title', 'title', 'file_url', 'date_uploaded']

class AssignmentSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.user.username')
    course_title = serializers.ReadOnlyField(source='course.title')

    class Meta:
        model = Assignment
        fields = ['id', 'student', 'student_name', 'course', 'course_title', 'title', 'description', 'due_date', 'status', 'submission_url']

class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = '__all__'

class GalleryImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = GalleryImage
        fields = '__all__'
