from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_student, name='register'),
    path('login/', views.login_user, name='login'),
    path('courses/', views.course_list_create, name='course_list_create'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    path('batches/', views.batch_list_create, name='batch_list_create'),
    path('enroll-pay/', views.enroll_and_pay, name='enroll_and_pay'),
    path('student-dashboard/<int:student_id>/', views.student_dashboard_details, name='student_dashboard_details'),
    path('schedules/', views.class_schedule_list_create, name='class_schedule_list_create'),
    path('join-class/', views.join_class_and_mark_attendance, name='join_class_and_mark_attendance'),
    path('admin-dashboard/', views.admin_dashboard_summary, name='admin_dashboard_summary'),
    path('faculty-intake/', views.submit_faculty_intake, name='faculty_intake'),
    
    # CMS & Expanded Actions
    path('cms/students/<int:pk>/toggle/', views.toggle_student_active, name='toggle_student_active'),
    path('cms/faculty/<int:pk>/toggle/', views.toggle_faculty_active, name='toggle_faculty_active'),
    path('cms/banners/', views.manage_banners, name='manage_banners'),
    path('cms/banners/<int:pk>/toggle/', views.toggle_banner_active, name='toggle_banner_active'),
    path('cms/gallery/', views.manage_gallery, name='manage_gallery'),
    path('cms/gallery/<int:pk>/toggle/', views.toggle_gallery_active, name='toggle_gallery_active'),
    path('cms/upload-note/', views.upload_note, name='upload_note'),
    path('cms/issue-cert/', views.issue_certificate, name='issue_certificate'),
    path('cms/send-announcement/', views.send_announcement, name='send_announcement'),
    path('assignments/submit/', views.submit_assignment, name='submit_assignment'),
    path('assignments/<int:pk>/grade/', views.grade_assignment, name='grade_assignment'),
]

