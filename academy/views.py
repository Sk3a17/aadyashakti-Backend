import random
import uuid
from datetime import datetime, timedelta
from django.shortcuts import render
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import StudentProfile, Course, Batch, Enrollment, Payment, ClassSchedule, Attendance, Certificate, AutomationLog, FacultyProfile, Banner, GalleryImage, Note, Assignment, Role

User = get_user_model()
from .serializers import (
    UserSerializer, StudentProfileSerializer, CourseSerializer, BatchSerializer, 
    EnrollmentSerializer, PaymentSerializer, ClassScheduleSerializer, 
    AttendanceSerializer, CertificateSerializer, AutomationLogSerializer,
    FacultyProfileSerializer, BannerSerializer, GalleryImageSerializer, NoteSerializer, AssignmentSerializer
)

# --- AUTHENTICATION ---
@api_view(['POST'])
def register_student(request):
    data = request.data
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    phone = data.get('phone', '')
    address = data.get('address', '')
    
    # New Registration Form details
    dob = data.get('dob')
    gender = data.get('gender')
    photo_url = data.get('photo_url', '')
    emergency_contact = data.get('emergency_contact', '')
    online_offline = data.get('online_offline', 'Online')
    start_date = data.get('start_date')
    medical_conditions = data.get('medical_conditions', '')
    medications = data.get('medications', '')
    injuries = data.get('injuries', '')
    yoga_experience = data.get('yoga_experience', '')
    goals = data.get('goals', '')
    signature = data.get('signature', '')
    declaration_date = data.get('declaration_date')

    if not username or not password or not email:
        return Response({'error': 'Username, email, and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

    user_serializer = UserSerializer(data={
        'username': username,
        'email': email,
        'password': password,
        'first_name': data.get('first_name', ''),
        'last_name': data.get('last_name', '')
    })
    
    if user_serializer.is_valid():
        user = user_serializer.save()
        student_role, _ = Role.objects.get_or_create(name='STUDENT')
        user.role = student_role
        user.save()
        profile = StudentProfile.objects.create(
            user=user,
            phone=phone,
            address=address,
            whatsapp_active=True,
            dob=dob if dob else None,
            gender=gender,
            photo_url=photo_url,
            emergency_contact=emergency_contact,
            online_offline=online_offline,
            start_date=start_date if start_date else None,
            medical_conditions=medical_conditions,
            medications=medications,
            injuries=injuries,
            yoga_experience=yoga_experience,
            goals=goals,
            signature=signature,
            declaration_date=declaration_date if declaration_date else None
        )
        profile_serializer = StudentProfileSerializer(profile)
        return Response(profile_serializer.data, status=status.HTTP_201_CREATED)
    
    return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def submit_faculty_intake(request):
    serializer = FacultyProfileSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def login_user(request):
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({'error': 'Please provide both username and password.'}, status=status.HTTP_400_BAD_REQUEST)

    user = authenticate(username=username, password=password)

    if user:
        # Check if student profile exists, otherwise create it (e.g. for superusers)
        profile, created = StudentProfile.objects.get_or_create(user=user)
        profile_serializer = StudentProfileSerializer(profile)
        
        is_admin = user.is_staff or user.is_superuser
        role_name = user.role.name if user.role else ('ADMIN' if is_admin else 'STUDENT')
        
        return Response({
            'token': 'mock-session-token-' + str(uuid.uuid4())[:8],
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'is_admin': is_admin,
                'role': role_name,
            },
            'profile': profile_serializer.data
        }, status=status.HTTP_200_OK)
    
    return Response({'error': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)


# --- COURSES ---
@api_view(['GET', 'POST'])
def course_list_create(request):
    if request.method == 'GET':
        courses = Course.objects.all()
        serializer = CourseSerializer(courses, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Admin restriction mock or check
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def course_detail(request, pk):
    try:
        course = Course.objects.get(pk=pk)
    except Course.DoesNotExist:
        return Response({'error': 'Course not found'}, status=status.HTTP_404_NOT_FOUND)
    
    serializer = CourseSerializer(course)
    return Response(serializer.data)


# --- BATCHES ---
@api_view(['GET', 'POST'])
def batch_list_create(request):
    if request.method == 'GET':
        course_id = request.query_params.get('course_id')
        if course_id:
            batches = Batch.objects.filter(course_id=course_id)
        else:
            batches = Batch.objects.all()
        serializer = BatchSerializer(batches, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = BatchSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# --- ENROLLMENT & PAYMENT FLOW ---
@api_view(['POST'])
def enroll_and_pay(request):
    """
    Simulates enrolling a student and completing the payment workflow:
    1. Select/Verify Course & Student
    2. Save Payment with method/transaction
    3. Auto-create Enrollment
    4. Auto-assign a Batch if active batches exist
    5. Trigger Simulated Welcome Email & WhatsApp confirmation
    6. Return success
    """
    data = request.data
    student_id = data.get('student_id')
    course_id = data.get('course_id')
    amount = data.get('amount')
    payment_method = data.get('payment_method', 'UPI')
    transaction_id = data.get('transaction_id', 'TXN-' + str(uuid.uuid4())[:12].upper())

    if not student_id or not course_id or not amount:
        return Response({'error': 'student_id, course_id, and amount are required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        student = StudentProfile.objects.get(pk=student_id)
    except StudentProfile.DoesNotExist:
        return Response({'error': 'Student profile not found.'}, status=status.HTTP_404_NOT_FOUND)

    try:
        course = Course.objects.get(pk=course_id)
    except Course.DoesNotExist:
        return Response({'error': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)

    # 1. Save Payment
    payment = Payment.objects.create(
        student=student,
        course=course,
        amount=amount,
        transaction_id=transaction_id,
        payment_method=payment_method,
        status="SUCCESS"
    )

    # 2. Assign Batch (use explicit batch_id if provided, otherwise find first active batch for the course)
    batch_id = data.get('batch_id')
    batch = None
    if batch_id:
        try:
            batch = Batch.objects.get(pk=batch_id, course=course)
        except Batch.DoesNotExist:
            pass
            
    if not batch:
        batch = Batch.objects.filter(course=course, is_active=True).first()
    if not batch:
        batch = Batch.objects.create(
            course=course,
            name="General Batch",
            timings=course.timings,
            is_active=True
        )

    # 3. Create Enrollment
    enrollment = Enrollment.objects.create(
        student=student,
        course=course,
        batch=batch,
        is_active=True
    )

    # 4. Trigger WhatsApp Welcome & Confirmation
    whatsapp_content = (
        f"Namaste {student.user.first_name or student.user.username}! 🙏 "
        f"Welcome to Aadya Shakti Yoga Shala. Your payment of ₹{amount} for the course "
        f"'{course.title}' was successful. Transaction ID: {transaction_id}. "
        f"Your course is unlocked. You have been assigned to: {batch.name} ({batch.timings}). "
        f"Log in to your dashboard to access live classes and study materials."
    )
    AutomationLog.objects.create(
        student=student,
        message_type="Welcome & Payment Confirmation",
        channel="WhatsApp",
        content=whatsapp_content,
        status="SENT"
    )

    # 5. Trigger Email Welcome
    email_content = (
        f"Subject: Welcome to Aadya Shakti Yoga Shala - Invoice & Course Unlocked\n\n"
        f"Hello {student.user.first_name or student.user.username},\n\n"
        f"Thank you for registering at Aadya Shakti Yoga Shala.\n\n"
        f"INVOICE DETAILS:\n"
        f"Course: {course.title}\n"
        f"Amount: ₹{amount}\n"
        f"Transaction ID: {transaction_id}\n"
        f"Payment Method: {payment_method}\n"
        f"Status: PAID\n\n"
        f"Your account has been configured. You can now access all recordings, download notes, "
        f"and join daily live classes directly from your Student Dashboard.\n\n"
        f"Best regards,\n"
        f"Aadya Shakti Support Team"
    )
    AutomationLog.objects.create(
        student=student,
        message_type="Welcome Email & Invoice",
        channel="Email",
        content=email_content,
        status="SENT"
    )

    return Response({
        'message': 'Enrollment & Payment successful. Notifications sent.',
        'enrollment_id': enrollment.id,
        'payment_id': payment.id,
        'batch_id': batch.id
    }, status=status.HTTP_201_CREATED)


# --- DASHBOARD & PORTALS ---
@api_view(['GET'])
def student_dashboard_details(request, student_id):
    try:
        student = StudentProfile.objects.get(pk=student_id)
    except StudentProfile.DoesNotExist:
        return Response({'error': 'Student profile not found.'}, status=status.HTTP_404_NOT_FOUND)

    enrollments = Enrollment.objects.filter(student=student, is_active=True)
    payments = Payment.objects.filter(student=student)
    certificates = Certificate.objects.filter(student=student)
    logs = AutomationLog.objects.filter(student=student).order_by('-timestamp')
    
    # Load student assignments & notes
    assignments = Assignment.objects.filter(student=student).order_by('due_date')
    course_ids = enrollments.values_list('course_id', flat=True)
    notes = Note.objects.filter(course_id__in=course_ids).order_by('-date_uploaded')

    # Get active schedules
    batch_ids = enrollments.values_list('batch_id', flat=True)
    schedules = ClassSchedule.objects.filter(batch_id__in=batch_ids).order_by('-scheduled_time')
    
    # Calculate attendance percentage
    total_classes = schedules.count()
    attended_classes = Attendance.objects.filter(student=student, status="Present").count()
    attendance_rate = (attended_classes / total_classes * 100) if total_classes > 0 else 100.0

    return Response({
        'enrollments': EnrollmentSerializer(enrollments, many=True).data,
        'payments': PaymentSerializer(payments, many=True).data,
        'schedules': ClassScheduleSerializer(schedules, many=True).data,
        'certificates': CertificateSerializer(certificates, many=True).data,
        'assignments': AssignmentSerializer(assignments, many=True).data,
        'notes': NoteSerializer(notes, many=True).data,
        'attendance_stats': {
            'total_classes': total_classes,
            'attended_classes': attended_classes,
            'attendance_rate': round(attendance_rate, 2)
        },
        'automation_logs': AutomationLogSerializer(logs[:15], many=True).data
    })


# --- LIVE CLASS WORKFLOW & SCHEDULES ---
@api_view(['GET', 'POST'])
def class_schedule_list_create(request):
    if request.method == 'GET':
        batch_id = request.query_params.get('batch_id')
        if batch_id:
            schedules = ClassSchedule.objects.filter(batch_id=batch_id).order_by('scheduled_time')
        else:
            schedules = ClassSchedule.objects.all().order_by('scheduled_time')
        serializer = ClassScheduleSerializer(schedules, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        # Admin creates class schedule
        serializer = ClassScheduleSerializer(data=request.data)
        if serializer.is_valid():
            schedule = serializer.save()

            # Simulate sending WhatsApp & Email reminder 30 minutes before class (simulated immediately for demo)
            batch = schedule.batch
            enrollments = Enrollment.objects.filter(batch=batch, is_active=True)
            
            for enrollment in enrollments:
                student = enrollment.student
                # WhatsApp reminder
                whatsapp_content = (
                    f"Reminder: Your class '{schedule.title}' for batch '{batch.name}' starts soon "
                    f"at {schedule.scheduled_time.strftime('%I:%M %p')}. "
                    f"Click to join now and mark attendance: {schedule.youtube_live_url}"
                )
                AutomationLog.objects.create(
                    student=student,
                    message_type="Class Reminder",
                    channel="WhatsApp",
                    content=whatsapp_content,
                    status="SENT"
                )

                # Email reminder
                email_content = (
                    f"Subject: Live Class Starting Soon: {schedule.title}\n\n"
                    f"Hello {student.user.first_name or student.user.username},\n\n"
                    f"Your live session '{schedule.title}' is scheduled to start in 30 minutes.\n\n"
                    f"Date/Time: {schedule.scheduled_time.strftime('%d-%b-%Y %I:%M %p')}\n"
                    f"Join Link: {schedule.youtube_live_url}\n\n"
                    f"Clicking the link will automatically record your attendance in the portal.\n\n"
                    f"Warm regards,\nAadya Shakti Yoga Shala"
                )
                AutomationLog.objects.create(
                    student=student,
                    message_type="Class Reminder",
                    channel="Email",
                    content=email_content,
                    status="SENT"
                )

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# --- ATTENDANCE ---
@api_view(['POST'])
def join_class_and_mark_attendance(request):
    """
    Called when a student clicks 'Join Class'.
    1. Mark attendance for the schedule as 'Present' (handles uniqueness).
    2. Automatically checks if student qualifies for certificate (e.g. attendance >= 80%).
    """
    student_id = request.data.get('student_id')
    schedule_id = request.data.get('schedule_id')

    if not student_id or not schedule_id:
        return Response({'error': 'student_id and schedule_id are required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        student = StudentProfile.objects.get(pk=student_id)
        schedule = ClassSchedule.objects.get(pk=schedule_id)
    except (StudentProfile.DoesNotExist, ClassSchedule.DoesNotExist):
        return Response({'error': 'Student or Class Schedule not found.'}, status=status.HTTP_404_NOT_FOUND)

    # 1. Mark Attendance
    attendance, created = Attendance.objects.get_or_create(
        student=student,
        class_schedule=schedule,
        defaults={'status': 'Present'}
    )

    # 2. Check if student qualifies for certificate for the course
    # For simplicity, if the student has attended >= 2 classes for this course, issue a certificate automatically
    course = schedule.batch.course
    all_course_schedules = ClassSchedule.objects.filter(batch__course=course)
    student_attendances = Attendance.objects.filter(student=student, class_schedule__batch__course=course, status="Present").count()
    
    # Auto-generation trigger logic: if student attended at least 2 sessions and doesn't have a certificate yet
    has_cert = Certificate.objects.filter(student=student, course=course).exists()
    cert_data = None
    if student_attendances >= 2 and not has_cert:
        cert_id = f"CERT-{uuid.uuid4().hex[:8].upper()}"
        pdf_name = f"certificate_{cert_id.lower()}.pdf"
        certificate = Certificate.objects.create(
            student=student,
            course=course,
            certificate_id=cert_id,
            pdf_url=f"/media/certificates/{pdf_name}"
        )
        cert_data = CertificateSerializer(certificate).data

        # Log automation notifications for certificate issue
        whatsapp_content = (
            f"Congratulations {student.user.first_name or student.user.username}! 🎓 "
            f"You have successfully completed the course '{course.title}' with excellent attendance. "
            f"Your certificate has been issued (ID: {cert_id}). "
            f"You can view and download it inside your dashboard."
        )
        AutomationLog.objects.create(
            student=student,
            message_type="Certificate Notification",
            channel="WhatsApp",
            content=whatsapp_content,
            status="SENT"
        )
        
        email_content = (
            f"Subject: Course Completion Certificate - {course.title}\n\n"
            f"Dear {student.user.first_name or student.user.username},\n\n"
            f"Congratulations on completing your yoga journey for the course '{course.title}'!\n\n"
            f"Your performance and consistency are highly appreciated. We have generated your "
            f"course completion certificate (ID: {cert_id}).\n\n"
            f"Please download the attached PDF template or retrieve it from your dashboard.\n\n"
            f"Best wishes,\nAadya Shakti Yoga Shala"
        )
        AutomationLog.objects.create(
            student=student,
            message_type="Certificate Email",
            channel="Email",
            content=email_content,
            status="SENT"
        )

    return Response({
        'message': 'Attendance registered successfully.',
        'attendance': AttendanceSerializer(attendance).data,
        'certificate_issued': cert_data is not None,
        'certificate': cert_data
    })


# --- ADMIN CONTROLS & LOGS ---
@api_view(['GET'])
def admin_dashboard_summary(request):
    students = StudentProfile.objects.exclude(user__is_superuser=True)
    faculty = FacultyProfile.objects.all()
    banners = Banner.objects.all()
    gallery = GalleryImage.objects.all()
    assignments = Assignment.objects.all().order_by('-due_date')
    attendance = Attendance.objects.all().order_by('-timestamp')
    
    total_students = students.count()
    total_courses = Course.objects.count()
    total_payments = Payment.objects.filter(status="SUCCESS").count()
    
    revenue_sum = sum(p.amount for p in Payment.objects.filter(status="SUCCESS"))
    
    recent_payments = Payment.objects.all().order_by('-date_paid')[:25] # Show all payments
    recent_logs = AutomationLog.objects.all().order_by('-timestamp')[:30]

    return Response({
        'stats': {
            'total_students': total_students,
            'total_courses': total_courses,
            'total_payments': total_payments,
            'total_revenue': float(revenue_sum)
        },
        'recent_payments': PaymentSerializer(recent_payments, many=True).data,
        'recent_automation_logs': AutomationLogSerializer(recent_logs, many=True).data,
        'students': StudentProfileSerializer(students, many=True).data,
        'faculty': FacultyProfileSerializer(faculty, many=True).data,
        'banners': BannerSerializer(banners, many=True).data,
        'gallery': GalleryImageSerializer(gallery, many=True).data,
        'assignments': AssignmentSerializer(assignments, many=True).data,
        'attendance': AttendanceSerializer(attendance, many=True).data,
    })

# --- CMS & DASHBOARD STATE TOGGLES ---
@api_view(['POST'])
def toggle_student_active(request, pk):
    try:
        student = StudentProfile.objects.get(pk=pk)
    except StudentProfile.DoesNotExist:
        return Response({'error': 'Student not found.'}, status=status.HTTP_404_NOT_FOUND)
    
    student.is_active = not student.is_active
    student.save()
    student.user.is_active = student.is_active
    student.user.save()
    return Response({'id': student.id, 'is_active': student.is_active})

@api_view(['POST'])
def toggle_faculty_active(request, pk):
    try:
        faculty = FacultyProfile.objects.get(pk=pk)
    except FacultyProfile.DoesNotExist:
        return Response({'error': 'Faculty not found.'}, status=status.HTTP_404_NOT_FOUND)
    
    faculty.is_active = not faculty.is_active
    faculty.save()
    return Response({'id': faculty.id, 'is_active': faculty.is_active})

@api_view(['GET', 'POST'])
def manage_banners(request):
    if request.method == 'GET':
        banners = Banner.objects.all()
        return Response(BannerSerializer(banners, many=True).data)
    elif request.method == 'POST':
        serializer = BannerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def toggle_banner_active(request, pk):
    try:
        banner = Banner.objects.get(pk=pk)
    except Banner.DoesNotExist:
        return Response({'error': 'Banner not found.'}, status=status.HTTP_404_NOT_FOUND)
    
    banner.is_active = not banner.is_active
    banner.save()
    return Response({'id': banner.id, 'is_active': banner.is_active})

@api_view(['GET', 'POST'])
def manage_gallery(request):
    if request.method == 'GET':
        images = GalleryImage.objects.all()
        return Response(GalleryImageSerializer(images, many=True).data)
    elif request.method == 'POST':
        serializer = GalleryImageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def toggle_gallery_active(request, pk):
    try:
        image = GalleryImage.objects.get(pk=pk)
    except GalleryImage.DoesNotExist:
        return Response({'error': 'Gallery image not found.'}, status=status.HTTP_404_NOT_FOUND)
    
    image.is_active = not image.is_active
    image.save()
    return Response({'id': image.id, 'is_active': image.is_active})

@api_view(['POST'])
def upload_note(request):
    serializer = NoteSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def issue_certificate(request):
    student_id = request.data.get('student_id')
    course_id = request.data.get('course_id')
    if not student_id or not course_id:
        return Response({'error': 'student_id and course_id are required.'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        student = StudentProfile.objects.get(pk=student_id)
        course = Course.objects.get(pk=course_id)
    except (StudentProfile.DoesNotExist, Course.DoesNotExist):
        return Response({'error': 'Student or Course not found.'}, status=status.HTTP_404_NOT_FOUND)
    
    cert_id = f"CERT-{uuid.uuid4().hex[:8].upper()}"
    pdf_url = f"https://www.aadyashakti.com/certificates/{cert_id}.pdf"
    
    certificate, created = Certificate.objects.get_or_create(
        student=student,
        course=course,
        defaults={'certificate_id': cert_id, 'pdf_url': pdf_url}
    )
    
    # create logs
    AutomationLog.objects.create(
        student=student,
        message_type="Certificate Issued Notification",
        channel="WhatsApp",
        content=f"Congratulations {student.user.first_name}! Your certificate for {course.title} has been issued. ID: {cert_id}.",
        status="SENT"
    )
    AutomationLog.objects.create(
        student=student,
        message_type="Certificate Issued Email",
        channel="Email",
        content=f"Subject: Digital Certificate Issued - {course.title}\n\nDear {student.user.first_name},\nYour digital completion certificate for {course.title} is now active. Certificate ID: {cert_id}. Please review inside your academy dashboard.",
        status="SENT"
    )
    
    return Response(CertificateSerializer(certificate).data, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def send_announcement(request):
    title = request.data.get('title')
    message = request.data.get('message')
    if not title or not message:
        return Response({'error': 'title and message are required.'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Broadcast announcement to all students via mock logs
    students = StudentProfile.objects.all()
    for student in students:
        AutomationLog.objects.create(
            student=student,
            message_type="Announcement Broadcast",
            channel="Email",
            content=f"Announcement: {title}\n\n{message}",
            status="SENT"
        )
    return Response({'message': f'Announcement sent successfully to {students.count()} students.'})

@api_view(['POST'])
def submit_assignment(request):
    student_id = request.data.get('student_id')
    assignment_id = request.data.get('assignment_id')
    submission_url = request.data.get('submission_url', '')
    
    try:
        assignment = Assignment.objects.get(pk=assignment_id, student_id=student_id)
    except Assignment.DoesNotExist:
        return Response({'error': 'Assignment not found.'}, status=status.HTTP_404_NOT_FOUND)
    
    assignment.submission_url = submission_url
    assignment.status = 'SUBMITTED'
    assignment.save()
    
    # Automation Log for submit
    AutomationLog.objects.create(
        student=assignment.student,
        message_type="Assignment Submission Alert",
        channel="Email",
        content=f"We have received your assignment submission for '{assignment.title}'. Our instructors will grade it shortly.",
        status="SENT"
    )
    return Response(AssignmentSerializer(assignment).data)

@api_view(['POST'])
def grade_assignment(request, pk):
    try:
        assignment = Assignment.objects.get(pk=pk)
    except Assignment.DoesNotExist:
        return Response({'error': 'Assignment not found.'}, status=status.HTTP_404_NOT_FOUND)
    
    grade = request.data.get('grade', 'GRADED')
    assignment.status = grade
    assignment.save()
    
    # Log grading
    AutomationLog.objects.create(
        student=assignment.student,
        message_type="Assignment Graded Notification",
        channel="WhatsApp",
        content=f"Namaste {assignment.student.user.first_name}! Your assignment '{assignment.title}' has been graded. Status: {grade}.",
        status="SENT"
    )
    return Response(AssignmentSerializer(assignment).data)
