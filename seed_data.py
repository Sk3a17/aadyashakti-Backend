import os
import django
from django.utils import timezone
from datetime import timedelta

# Set up django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yoga_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from academy.models import StudentProfile, Course, Batch, Enrollment, Payment, ClassSchedule, Attendance, Certificate, AutomationLog, Banner, GalleryImage, Assignment, Note, FacultyProfile, Role

User = get_user_model()

def seed():
    print("Seeding database...")
    
    # 0. Create Roles
    admin_role, _ = Role.objects.get_or_create(name='ADMIN')
    faculty_role, _ = Role.objects.get_or_create(name='FACULTY')
    student_role, _ = Role.objects.get_or_create(name='STUDENT')
    
    # 1. Create Users
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser('admin', 'admin@aadyashakti.com', 'adminpass')
        admin.first_name = "Nirmal"
        admin.last_name = "Teacher"
        admin.role = admin_role
        admin.save()
        print("Admin user created (admin/adminpass)")
        
    student_user, created = User.objects.get_or_create(username='student')
    if created:
        student_user.set_password('studentpass')
        student_user.first_name = "Rahul"
        student_user.last_name = "Sharma"
        student_user.email = "rahul@gmail.com"
        student_user.role = student_role
        student_user.save()
        print("Student user created (student/studentpass)")
        
    faculty_user, created = User.objects.get_or_create(username='faculty')
    if created:
        faculty_user.set_password('facultypass')
        faculty_user.first_name = "Amit"
        faculty_user.last_name = "Patel"
        faculty_user.email = "amit@aadyashakti.com"
        faculty_user.role = faculty_role
        faculty_user.save()
        print("Faculty user created (faculty/facultypass)")
        
    student_profile, created = StudentProfile.objects.get_or_create(
        user=student_user,
        defaults={
            'phone': '+919876543210',
            'address': '123 Peace Street, Bhubaneswar, Odisha',
            'whatsapp_active': True
        }
    )
    print("Student profile configured.")

    # 2. Create Courses
    courses_data = [
        {
            'title': 'Beginner Yoga',
            'description': 'Master the foundations of Hatha and Vinyasa Yoga. Focus on basic postures (asanas), alignment, and breath awareness.',
            'duration': '3 Months',
            'fees': 1500.00,
            'timings': 'Morning: 6-7 AM, Evening: 6-7 PM',
            'language': 'English & Hindi',
            'syllabus': 'Week 1-4: Introduction to Hatha Postures\nWeek 5-8: Sun Salutations & Breath Control\nWeek 9-12: Intro to Vinyasa Flow & Balancing Postures',
            'certificate_details': 'Foundation Certificate in Yoga by Aadya Shakti Yoga Shala'
        },
        {
            'title': 'Intermediate Yoga',
            'description': 'Deepen your practice. Explore advanced backbends, inversions, arm balances, and flow sequences.',
            'duration': '3 Months',
            'fees': 2000.00,
            'timings': 'Morning: 7-8 AM, Evening: 7-8 PM',
            'language': 'English & Hindi',
            'syllabus': 'Week 1-4: Core Strengthening & Arm Balances\nWeek 5-8: Deep Backbends & Heart Openers\nWeek 9-12: Introduction to Headstand & Forearm Stand',
            'certificate_details': 'Intermediate Yoga Practitioner Certificate by Aadya Shakti'
        },
        {
            'title': 'Advanced Yoga',
            'description': 'Intense spiritual and physical yoga training. Highly recommended for seasoned practitioners.',
            'duration': '3 Months',
            'fees': 2500.00,
            'timings': 'Morning: 5:30-6:30 AM',
            'language': 'English',
            'syllabus': 'Week 1-4: Advanced Inversions & Transitions\nWeek 5-8: Chakra Activation & Bhandas\nWeek 9-12: Yoga Nidra & Deep Meditation States',
            'certificate_details': 'Advanced Yoga Accomplishment Certificate'
        },
        {
            'title': 'Pranayama & Breathwork',
            'description': 'Learn ancient yogic breathing techniques to cleanse the nervous system, reduce stress, and improve lung capacity.',
            'duration': '1 Month',
            'fees': 1000.00,
            'timings': 'Morning: 6:00-6:45 AM',
            'language': 'English & Hindi',
            'syllabus': 'Module 1: Nadi Shodhana & Kapalabhati\nModule 2: Bhastrika, Sheetali & Ujjayi Breathing\nModule 3: Kumbhaka (Breath Retention) & Prana Channels',
            'certificate_details': 'Pranayama Specialist Certificate'
        },
        {
            'title': 'Meditation & Mindfulness',
            'description': 'Discover inner peace through Guided Meditation, Zen practices, Trataka (gazing), and Mantra Chanting.',
            'duration': '1 Month',
            'fees': 1000.00,
            'timings': 'Evening: 8:00-8:45 PM',
            'language': 'English, Hindi & Odia',
            'syllabus': 'Module 1: Breath Awareness & Body Scan\nModule 2: Sound and Mantra Meditation\nModule 3: Mindfulness & Loving-Kindness Meditation',
            'certificate_details': 'Mindfulness Practitioner Certificate'
        },
        {
            'title': 'Bhagavad Gita Classes',
            'description': 'A journey into spiritual wisdom. Study selected verses of the Gita and apply them to modern-day decision making.',
            'duration': '2 Months',
            'fees': 500.00,
            'timings': 'Sunday: 4:00-6:00 PM',
            'language': 'Hindi & Odia',
            'syllabus': 'Chapter 1-3: Karma Yoga & Duties\nChapter 4-6: Jnana Yoga & Self-Control\nChapter 7-12: Bhakti Yoga & Devotion',
            'certificate_details': 'Gita Studies Completion Certificate'
        },
        {
            'title': 'Yoga Teacher Training (YTT 200)',
            'description': 'Become a certified Yoga teacher. Comprehensive study of anatomy, philosophy, teaching methodologies, and practical adjustment sessions.',
            'duration': '6 Months',
            'fees': 15000.00,
            'timings': 'Weekend: 7 AM - 12 PM',
            'language': 'English',
            'syllabus': 'Module 1: Yoga Philosophy & Patanjali Sutras\nModule 2: Anatomy, Physiology & Bio-Mechanics\nModule 3: Teaching Methodology & Practical Adjustments\nModule 4: Final Assessments & Teaching Practicum',
            'certificate_details': '200-Hour RYT (Registered Yoga Teacher) Certificate'
        },
        {
            'title': 'Online Live Classes',
            'description': 'Daily general yoga classes streamed live for weight loss, flexibility, and overall wellness. Best for home workouts.',
            'duration': '1 Month',
            'fees': 1200.00,
            'timings': 'Multiple Slots: 6 AM, 7 AM, 5 PM, 6 PM',
            'language': 'English & Hindi',
            'syllabus': 'Daily Hatha Yoga flow, Surya Namaskar, Core alignment exercises, Cool-down stretching.',
            'certificate_details': 'Aadya Shakti Attendance Certificate'
        }
    ]

    created_courses = {}
    for c_info in courses_data:
        course, created = Course.objects.get_or_create(
            title=c_info['title'],
            defaults=c_info
        )
        created_courses[course.title] = course
        if created:
            print(f"Created Course: {course.title}")

    # 3. Create Batches
    batches_to_create = [
        {'course': created_courses['Beginner Yoga'], 'name': 'Morning Batch A', 'timings': '06:00 AM - 07:00 AM'},
        {'course': created_courses['Beginner Yoga'], 'name': 'Evening Batch B', 'timings': '06:00 PM - 07:00 PM'},
        {'course': created_courses['Intermediate Yoga'], 'name': 'Morning Batch A', 'timings': '07:00 AM - 08:00 AM'},
        {'course': created_courses['Meditation & Mindfulness'], 'name': 'Evening Batch A', 'timings': '08:00 PM - 08:45 PM'},
        {'course': created_courses['Pranayama & Breathwork'], 'name': 'Morning Batch A', 'timings': '06:00 AM - 06:45 AM'},
    ]

    created_batches = {}
    for b_info in batches_to_create:
        batch, created = Batch.objects.get_or_create(
            course=b_info['course'],
            name=b_info['name'],
            defaults={'timings': b_info['timings'], 'is_active': True}
        )
        created_batches[f"{batch.course.title} - {batch.name}"] = batch
        if created:
            print(f"Created Batch: {batch}")

    # 4. Enroll Student in some courses
    beginner_course = created_courses['Beginner Yoga']
    beginner_batch = created_batches['Beginner Yoga - Morning Batch A']
    
    meditation_course = created_courses['Meditation & Mindfulness']
    meditation_batch = created_batches['Meditation & Mindfulness - Evening Batch A']

    # Beginner Yoga Enrollment & Payment
    e1, created = Enrollment.objects.get_or_create(
        student=student_profile,
        course=beginner_course,
        defaults={'batch': beginner_batch, 'is_active': True}
    )
    if created:
        Payment.objects.get_or_create(
            student=student_profile,
            course=beginner_course,
            amount=beginner_course.fees,
            transaction_id='TXN-DEMO12345678',
            payment_method='UPI',
            status='SUCCESS'
        )
        print("Enrolled student in Beginner Yoga")

    # Meditation Enrollment & Payment
    e2, created = Enrollment.objects.get_or_create(
        student=student_profile,
        course=meditation_course,
        defaults={'batch': meditation_batch, 'is_active': True}
    )
    if created:
        Payment.objects.get_or_create(
            student=student_profile,
            course=meditation_course,
            amount=meditation_course.fees,
            transaction_id='TXN-DEMO87654321',
            payment_method='Credit Card',
            status='SUCCESS'
        )
        print("Enrolled student in Meditation & Mindfulness")

    # 5. Create Schedules
    now = timezone.now()
    
    # Pre-scheduled classes for Beginner Yoga (Morning Batch A)
    # Some completed classes in the past:
    schedules_data = [
        {'title': 'Introduction to Yoga & Postures', 'offset_days': -5, 'youtube': 'https://www.youtube.com/watch?v=v7AYKZFraUA', 'completed': True},
        {'title': 'Surya Namaskar (Sun Salutations) Flow', 'offset_days': -3, 'youtube': 'https://www.youtube.com/watch?v=8mG8eF_qM_I', 'completed': True},
        {'title': 'Asanas for Flexibility & Balance', 'offset_days': -1, 'youtube': 'https://www.youtube.com/watch?v=NND5S9VvV5U', 'completed': True},
        # One live class today / upcoming:
        {'title': 'Gentle Vinyasa Flow & Stretching', 'offset_days': 0, 'youtube': 'https://www.youtube.com/watch?v=oBu-pQG6sTY', 'completed': False},
    ]

    for s_info in schedules_data:
        schedule_time = now + timedelta(days=s_info['offset_days'])
        # Set specific hour for morning classes (e.g. 6 AM)
        schedule_time = schedule_time.replace(hour=6, minute=0, second=0)
        
        schedule, created = ClassSchedule.objects.get_or_create(
            batch=beginner_batch,
            title=s_info['title'],
            defaults={
                'youtube_live_url': s_info['youtube'],
                'scheduled_time': schedule_time,
                'is_completed': s_info['completed']
            }
        )
        
        # If it was completed, mark student attendance to show reports
        if s_info['completed']:
            Attendance.objects.get_or_create(
                student=student_profile,
                class_schedule=schedule,
                defaults={'status': 'Present'}
            )
            print(f"Recorded completed class and attendance for: {schedule.title}")

    # 6. Create Automation Logs
    AutomationLog.objects.get_or_create(
        student=student_profile,
        message_type='Welcome Message',
        channel='WhatsApp',
        defaults={
            'content': f"Namaste {student_user.first_name}! 🙏 Welcome to Aadya Shakti Yoga Shala. We are glad to guide you on your wellness journey.",
            'status': 'SENT'
        }
    )
    AutomationLog.objects.get_or_create(
        student=student_profile,
        message_type='Payment Confirmation',
        channel='WhatsApp',
        defaults={
            'content': f"Payment Successful! You have successfully paid ₹1500 for 'Beginner Yoga'. Welcome email and invoice have been dispatched.",
            'status': 'SENT'
        }
    )
    AutomationLog.objects.get_or_create(
        student=student_profile,
        message_type='Welcome Email',
        channel='Email',
        defaults={
            'content': f"Subject: Welcome to Aadya Shakti Yoga Shala!\n\nDear {student_user.first_name},\nYour account is ready. Log in with your credentials to explore resources.",
            'status': 'SENT'
        }
    )
    print("Automation logs created.")

    # 7. Seed Banners
    banners_data = [
        {
            'image_url': 'assets/images/asana-alignment.jpg',
            'title': 'Master Asana Alignment',
            'tagline': 'Begin your journey with traditional Hatha alignment protocols.',
            'is_active': True
        },
        {
            'image_url': 'assets/images/pranayama.jpg',
            'title': 'Awaken Your Breath',
            'tagline': 'Deepen respiratory wellness and balance energetic pathways.',
            'is_active': True
        },
        {
            'image_url': 'assets/images/shala-sunrise.jpg',
            'title': 'Serene Shala Sunrise',
            'tagline': 'Experience spiritual awakening at our pristine beachside shala.',
            'is_active': True
        }
    ]
    for b in banners_data:
        Banner.objects.get_or_create(
            image_url=b['image_url'],
            defaults={'title': b['title'], 'tagline': b['tagline'], 'is_active': b['is_active']}
        )
    print("Carousel banners seeded.")

    # 8. Seed Gallery
    gallery_data = [
        {'image_url': 'assets/images/asana-alignment.jpg', 'caption': 'Asana Posture Alignment', 'is_active': True},
        {'image_url': 'assets/images/pranayama.jpg', 'caption': 'Pranayama Session', 'is_active': True},
        {'image_url': 'assets/images/shala-sunrise.jpg', 'caption': 'Serene Shala Sunrise', 'is_active': True},
        {'image_url': 'assets/images/vinyasa-flow.jpg', 'caption': 'Vinyasa Flow Practice', 'is_active': True},
        {'image_url': 'assets/images/stretching.jpg', 'caption': 'Yogic Stretching', 'is_active': True},
        {'image_url': 'assets/images/lotus-meditation.jpg', 'caption': 'Lotus Guided Meditation', 'is_active': True}
    ]
    for g in gallery_data:
        GalleryImage.objects.get_or_create(
            image_url=g['image_url'],
            defaults={'caption': g['caption'], 'is_active': g['is_active']}
        )
    print("Gallery images seeded.")

    # 9. Seed Notes & Study Materials
    course_obj = Course.objects.first()
    if course_obj:
        Note.objects.get_or_create(
            course=course_obj,
            title='Pranayama Breathing Guide PDF',
            defaults={'file_url': 'https://www.aadyashakit.com/materials/pranayama-guide.pdf'}
        )
        Note.objects.get_or_create(
            course=course_obj,
            title='Sanskrit Mantra Chants Sheet',
            defaults={'file_url': 'https://www.aadyashakit.com/materials/mantras-sheet.pdf'}
        )
        Note.objects.get_or_create(
            course=course_obj,
            title='Foundations of Hatha Yoga Postures',
            defaults={'file_url': 'https://www.aadyashakit.com/materials/hatha-foundations.pdf'}
        )
    print("Study materials notes seeded.")

    # 10. Seed Assignments
    if course_obj:
        Assignment.objects.get_or_create(
            student=student_profile,
            course=course_obj,
            title='Daily Surya Namaskar Practice Video',
            defaults={
                'description': 'Record and upload a 5-minute video practicing Surya Namaskar with proper breath synchronizations.',
                'due_date': timezone.now().date() + timedelta(days=5),
                'status': 'PENDING'
            }
        )
        Assignment.objects.get_or_create(
            student=student_profile,
            course=course_obj,
            title='Breathing Cycle Log Assignment',
            defaults={
                'description': 'Log your morning Nadi Shodhana durations and patterns for 7 consecutive days.',
                'due_date': timezone.now().date() + timedelta(days=10),
                'status': 'SUBMITTED',
                'submission_url': 'https://docs.google.com/spreadsheets/d/mock-sheet'
            }
        )
    print("Assignments seeded.")

    # 11. Seed a Pending Faculty Member
    FacultyProfile.objects.get_or_create(
        email='dev@aadyashakti.com',
        defaults={
            'full_name': 'Dr. Devendra Shastri',
            'professional_title': 'Ayurvedic Doctor',
            'dob': '1984-05-15',
            'city_country': 'Puri, India',
            'phone': '+919988776655',
            'degrees': 'B.A.M.S / M.D in Ayurveda',
            'certifications': 'Ayush Registered Doctor Registry #OR-4091',
            'registration_number': 'OR-4091',
            'years_of_experience': 14,
            'specializations': 'Panchakarma Treatment, pulse reading, Ayurvedic dietetics',
            'classes_treatments_offered': 'Pulse Diagnosing & Prakriti Consultation',
            'languages': 'English, Hindi, Odia, Sanskrit',
            'philosophy': 'Health is not just absence of disease, it is harmony of body, mind, and spirit.',
            'bio': 'Dr. Devendra Shastri has over 14 years of clinical experience in Ayurvedic science. He specializes in pulse diagnosis (Nadi Pariksha) and customized Panchakarma detox programs. He has helped thousands of patients align their bio-energies (doshas) and achieve lasting wellness through lifestyle corrections and classical therapies.',
            'consent_signature': 'Dr. Devendra Shastri',
            'is_active': False
        }
    )
    FacultyProfile.objects.get_or_create(
        email='priya@aadyashakti.com',
        defaults={
            'full_name': 'Priya Senapati',
            'professional_title': 'Yoga Instructor',
            'dob': '1992-09-20',
            'city_country': 'Bhubaneswar, India',
            'phone': '+919988776644',
            'degrees': 'M.A. in Yogic Science',
            'certifications': 'RYT-500 Yoga Alliance Certified Master',
            'registration_number': 'YA-500-9182',
            'years_of_experience': 8,
            'specializations': 'Vinyasa Flow, Ashtanga Alignment, Yoga Anatomy',
            'classes_treatments_offered': 'Ashtanga Mysore & Vinyasa Alignment',
            'languages': 'English, Hindi, Odia',
            'philosophy': 'Yoga is a light which once lit will never dim. The better your practice, the brighter your flame.',
            'bio': 'Priya Senapati is a dedicated Vinyasa Flow and Ashtanga alignment specialist with an academic background in Yogic Sciences. She teaches alignment-focused vinyasa programs that empower students to build strength, mobility, and breath-centered body intelligence. Her classes are challenging, inclusive, and anatomical.',
            'consent_signature': 'Priya Senapati',
            'is_active': True
        }
    )
    print("Faculty registry seeded.")
    print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed()
