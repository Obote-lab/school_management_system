import datetime
import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.shortcuts import HttpResponseRedirect
from django.contrib import messages
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from student_management_app.models import (
    Students, 
    Courses, 
    Subjects, 
    CustomUser, 
    Attendance, 
    AttendanceReport,
    LeaveReportStudents, 
    FeedBackStudents, 
    NotificationStudent,  
    SessionYearModel,
    OnlineClassRoom,
    StudentResult
    )

def student_home(request):
    student_obj = Students.objects.get(admin=request.user.id)
    course=Courses.objects.get(id=student_obj.course_id.id)
    subjects=Subjects.objects.filter(course_id=course).count()
    # Total attendance count
    attendance_total = AttendanceReport.objects.filter(student_id=student_obj).count()
    attendance_present = AttendanceReport.objects.filter(student_id=student_obj, status=True).count()
    attendance_absent = AttendanceReport.objects.filter(student_id=student_obj, status=False).count()

    # Calculate overall attendance percentage
    if attendance_total > 0:
        overall_attendance_percentage = (attendance_present / attendance_total) * 100
    else:
        overall_attendance_percentage = 0

    absence_percentage = 100 - overall_attendance_percentage
    course = Courses.objects.get(id=student_obj.course_id.id)
    subjects_data = Subjects.objects.filter(course_id=course)  # Get all subjects related to the student's course

    # Session and class data
    session_obj = SessionYearModel.objects.get(id=student_obj.session_year_id.id)
    class_room = OnlineClassRoom.objects.filter(subject__in=subjects_data, is_active=True, session_years=session_obj)

    subject_names = []  # To store subject names
    data_present = []
    data_absent = []
    data_present_percentage = []
    data_absent_percentage = []

    # Attendance data for each subject
    for subject in subjects_data:
        attendance = Attendance.objects.filter(subject_id=subject.id)
        attendance_present_count = AttendanceReport.objects.filter(attendance_id__in=attendance, status=True, student_id=student_obj.id).count()
        attendance_absent_count = AttendanceReport.objects.filter(attendance_id__in=attendance, status=False, student_id=student_obj.id).count()

        subject_names.append(subject.subject_name)
        data_present.append(attendance_present_count)
        data_absent.append(attendance_absent_count)

        # Calculate attendance percentage for each subject
        total_subject_attendance = attendance_present_count + attendance_absent_count
        if total_subject_attendance > 0:
            subject_attendance_percentage = (attendance_present_count / total_subject_attendance) * 100
        else:
            subject_attendance_percentage = 0

        data_present_percentage.append(subject_attendance_percentage)
        data_absent_percentage.append(100 - subject_attendance_percentage)

    return render(request, "student_template/student_home_template.html", {
        "total_attendance": attendance_total,
        "attendance_absent": attendance_absent,
        "attendance_present": attendance_present,
        "overall_attendance_percentage": overall_attendance_percentage,
        "absence_percentage": absence_percentage,  
        "subjects_data": subjects_data, 
        "subject_names": subject_names, 
        "subjects":subjects, 
        "data_name": subject_names,
        "data1": data_present,
        "data2": data_absent,
        "data_present_percentage": data_present_percentage,
        "data_absent_percentage": data_absent_percentage,
        "class_room": class_room
    })




def student_view_attendance(request):
    student=Students.objects.get(admin=request.user.id)
    course=student.course_id
    subjects=Subjects.objects.filter(course_id=course)
    return render(request,"student_template/student_view_attendance.html",{"subjects":subjects})


def student_view_attendance_post(request):
    subject_id = request.POST.get("subject")
    start_date = request.POST.get("start_date")
    end_date = request.POST.get("end_date")

    start_data_parse = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
    end_data_parse = datetime.datetime.strptime(end_date, "%Y-%m-%d").date()
    subject_obj = Subjects.objects.get(id=subject_id)
    user_object = CustomUser.objects.get(id=request.user.id)
    stud_obj = Students.objects.get(admin=user_object)

    attendance = Attendance.objects.filter(attendance_date__range=(start_data_parse, end_data_parse), subject_id=subject_obj)
    attendance_reports = AttendanceReport.objects.filter(attendance_id__in=attendance, student_id=stud_obj)

    total_attendance = attendance_reports.count()
    attendance_present = attendance_reports.filter(status=True).count()
    attendance_absent = attendance_reports.filter(status=False).count()


    

    if total_attendance > 0:

        presence_percentage = (attendance_present / total_attendance) * 100
        absence_percentage = (attendance_absent / total_attendance) * 100
    else:
        presence_percentage = absence_percentage = 0

    return render(request, "student_template/student_attendance_data.html", {
        "attendance_reports": attendance_reports,
        "total_attendance": total_attendance,
        "attendance_present": attendance_present,
        "attendance_absent": attendance_absent,
        "presence_percentage": presence_percentage,
        "absence_percentage": absence_percentage
    })



def student_apply_leave(request):
    staff_obj = Students.objects.get(admin=request.user.id)
    leave_data=LeaveReportStudents.objects.filter(student_id=staff_obj)
    return render(request,"student_template/student_apply_leave.html",{"leave_data":leave_data})

def student_apply_leave_save(request):
    if request.method!="POST":
        return HttpResponseRedirect(reverse("student_apply_leave"))
    else:
        leave_date=request.POST.get("leave_date")
        leave_msg=request.POST.get("leave_msg")

        student_obj=Students.objects.get(admin=request.user.id)
        try:
            leave_report=LeaveReportStudents(student_id=student_obj,leave_date=leave_date,leave_message=leave_msg,leave_status=0)
            leave_report.save()
            messages.success(request, "Successfully Applied for Leave")
            return HttpResponseRedirect(reverse("student_apply_leave"))
        except:
            messages.error(request, "Failed To Apply for Leave")
            return HttpResponseRedirect(reverse("student_apply_leave"))



def student_profile(request):
    user=CustomUser.objects.get(id=request.user.id)
    student=Students.objects.get(admin=user)
    return render(request,"student_template/student_profile.html",{"user":user,"student":student})



def student_profile_save(request):
    if request.method != "POST":
        return HttpResponseRedirect(reverse("student_profile"))
    else:
        username = request.POST.get("username")
        email = request.POST.get("email")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        address = request.POST.get("address")
        password = request.POST.get("password")
        profile_pic = request.FILES.get("profile_pic")  # Matches template name

        try:
            customuser = CustomUser.objects.get(id=request.user.id)
            customuser.username = username
            customuser.email = email
            customuser.first_name = first_name
            customuser.last_name = last_name
            if password:
                customuser.set_password(password)
            customuser.save()

            student = Students.objects.get(admin=customuser)
            student.address = address
            if profile_pic:
                student.profile_pic = profile_pic  # Assign the uploaded file
            student.save()

            messages.success(request, "Successfully Updated Profile")
            return HttpResponseRedirect(reverse("student_profile"))
        except Exception as e:
            messages.error(request, f"Failed to Update Profile: {e}")
            return HttpResponseRedirect(reverse("student_profile"))




def student_feedback(request):
    staff_id=Students.objects.get(admin=request.user.id)
    feedback_data=FeedBackStudents.objects.filter(student_id=staff_id)
    return render(request,"student_template/student_feedback.html",{"feedback_data":feedback_data})

def student_feedback_save(request):
    if request.method!="POST":
        return HttpResponseRedirect(reverse("student_feedback"))
    else:
        feedback_msg=request.POST.get("feedback_msg")

        student_obj=Students.objects.get(admin=request.user.id)
        try:
            feedback=FeedBackStudents(student_id=student_obj,feedback=feedback_msg,feedback_reply="")
            feedback.save()
            messages.success(request, "Successfully Sent Feedback")
            return HttpResponseRedirect(reverse("student_feedback"))
        except:
            messages.error(request, "Failed To Send Feedback")
            return HttpResponseRedirect(reverse("student_feedback"))



@csrf_exempt
def student_fcmtoken_save(request):
    token=request.POST.get("token")
    try:
        student=Students.objects.get(admin=request.user.id)
        student.fcm_token=token
        student.save()
        return HttpResponse("True")
    except:
        return HttpResponse("False")


def student_all_notification(request):
    student=Students.objects.get(admin=request.user.id)
    notifications=NotificationStudent.objects.filter(student_id=student.id)
    return render(request,"student_template/all_notification.html",{"notifications":notifications})



def student_view_result(request):
    student=Students.objects.get(admin=request.user.id)
    studentresult=StudentResult.objects.filter(student_id=student.id)
    return render(request,"student_template/student_result.html",{"studentresult":studentresult})




def join_class_room(request,subject_id,session_year_id):
    session_year_obj=SessionYearModel.objects.get(id=session_year_id)
    subjects=Subjects.objects.filter(id=subject_id)
    if subjects.exists():
        session=SessionYearModel.objects.filter(id=session_year_obj.id)
        if session.exists():
            subject_obj=Subjects.objects.get(id=subject_id)
            course=Courses.objects.get(id=subject_obj.course_id.id)
            check_course=Students.objects.filter(admin=request.user.id,course_id=course.id)
            if check_course.exists():
                session_check=Students.objects.filter(admin=request.user.id,session_year_id=session_year_obj.id)
                if session_check.exists():
                    onlineclass=OnlineClassRoom.objects.get(session_years=session_year_id,subject=subject_id)
                    return render(request,"student_template/join_class_room_start.html",{"username":request.user.username,"password":onlineclass.room_pwd,"roomid":onlineclass.room_name})

                else:
                    return HttpResponse("This Online Session is Not For You")
            else:
                return HttpResponse("This Subject is Not For You")
        else:
            return HttpResponse("Session Year Not Found")
    else:
        return HttpResponse("Subject Not Found")




def student_dashboard(request):
    # Get all notifications for the logged-in user
    notifications = NotificationStudent.objects.filter(user=request.user).order_by('-created_at')
    unread_notifications = notifications.filter(is_read=False)

    # Pass both notifications and unread notifications to the template
    return render(request, 'student_template/staff_home_template.html', {
        'notifications': notifications,
        'unread_notifications': unread_notifications,
    })







