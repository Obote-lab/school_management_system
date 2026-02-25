from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver


# Create your models here.
class CustomUser(AbstractUser):
	user_type_data 			= ((1, "HOD"),(2,"Staff"), (3,"Student"))
	user_type 				= models.CharField(default=1, choices=user_type_data, max_length=10)


class SessionYearModel(models.Model):
	id                      = models.AutoField(primary_key=True)
	session_start_year      = models.DateField()
	session_end_year        = models.DateField()
	objects                 = models.Manager()



# creating admin HOD Model and Adding Fields
class AdminHOD(models.Model):
	id     		= models.AutoField(primary_key=True)
	admin 		= models.OneToOneField(CustomUser, on_delete=models.CASCADE)
	# name   	= models.CharField(max_length=25 0)
	# email 	= models.CharField(max_length=300)
	# password 	= models.CharField(max_length=255)
	profile_pic = models.ImageField(upload_to='admin_profile_pics/', null=True, blank=True)
	# contact		= models.IntegerField(null=True, default=0)
	created_at  = models.DateTimeField(auto_now_add=True)
	updated_at  = models.DateTimeField(auto_now_add=True)
	objects     = models.Manager()
#

# staff model
class Staff(models.Model):
	id 			= models.AutoField(primary_key=True)
	admin 		= models.OneToOneField(CustomUser, on_delete=models.CASCADE)
	# names 	= models.CharField(max_length=300)
	# email 	= models.CharField(max_length=300)
	# password  = models.CharField(max_length=300)
	profile_pic = models.ImageField(upload_to='staff_profile_pics/', null=True, blank=True)
	address 	= models.TextField(default="Not Provided")
	created_at  = models.DateTimeField(auto_now_add=True)
	updated_at  = models.DateTimeField(auto_now_add=True)
	fcm_token   = models.TextField(default="")
	objects     = models.Manager()

# course model
class Courses(models.Model):
	id 				= models.AutoField(primary_key=True)
	Course_name 	= models.CharField(max_length=300)
	created_at      = models.DateTimeField(auto_now_add=True)
	updated_at 		= models.DateTimeField(auto_now_add=True)
	objects     	= models.Manager()

# Subjects model
class Subjects(models.Model):
	id 				= models.AutoField(primary_key=True)
	subject_name 	= models.CharField(max_length=300)
	course_id 		= models.ForeignKey(Courses,on_delete=models.CASCADE, default=1)
	staff_id 		= models.ForeignKey(CustomUser, on_delete=models.CASCADE)
	created_at 		= models.DateTimeField(auto_now_add=True)
	updated_at 		= models.DateTimeField(auto_now_add=True)
	objects     	= models.Manager()
	

class Students(models.Model):
	id = models.AutoField(primary_key=True)
	admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
	gender = models.CharField(max_length=20)
	profile_pic = models.ImageField(upload_to='student_profile_pics/',  null=True,blank=True )
	address = models.TextField()
	course_id = models.ForeignKey(Courses, on_delete=models.DO_NOTHING)
	session_year_id = models.ForeignKey(SessionYearModel, on_delete=models.CASCADE)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)
	objects = models.Manager()


# Attendance model
class Attendance(models.Model):
	id 					= models.AutoField(primary_key=True)
	subject_id 			= models.ForeignKey(Subjects, on_delete=models.CASCADE)
	attendance_date 	= models.DateField()
	session_year_id     = models.ForeignKey(SessionYearModel, on_delete=models.CASCADE)
	created_at 			= models.DateTimeField(auto_now_add=True)
	updated_at 			= models.DateTimeField(auto_now_add=True)
	objects         	= models.Manager()

# AttendanceReport model
class AttendanceReport(models.Model):
	id 					= models.AutoField(primary_key=True)
	student_id 			= models.ForeignKey(Students, on_delete=models.CASCADE)
	attendance_id 		= models.ForeignKey(Attendance, on_delete=models.CASCADE)
	status 				= models.BooleanField(default=False)
	created_at          = models.DateTimeField(auto_now_add=True)
	updated_at          = models.DateTimeField(auto_now_add=True)
	objects          	= models.Manager()		



# A leaveReport for students model
class LeaveReportStudents(models.Model):
	id 				= models.AutoField(primary_key=True)
	student_id      = models.ForeignKey(Students, on_delete=models.CASCADE)
	leave_date      = models.CharField(max_length=250)
	leave_message   = models.TextField()
	leave_status    = models.IntegerField(default=0)
	created_at      = models.DateTimeField(auto_now_add=True)
	updated_at      = models.DateTimeField(auto_now_add=True)
	objects         = models.Manager()



# A leaveReport for staff model
class LeaveReportStaffs(models.Model):
	id 				= models.AutoField(primary_key=True)
	staff_id      	= models.ForeignKey(Staff, on_delete=models.CASCADE)
	leave_date      = models.CharField(max_length=250)
	leave_message   = models.TextField()
	leave_status    = models.IntegerField(default=0)
	created_at      = models.DateTimeField(auto_now_add=True)
	updated_at      = models.DateTimeField(auto_now_add=True)
	objects         = models.Manager()



class FeedBackStudents(models.Model):
    id          	= models.AutoField(primary_key=True)
    student_id  	= models.ForeignKey(Students, on_delete=models.CASCADE)
    feedback    	= models.TextField()
    feedback_reply  = models.TextField(default='waiting for reply')
    created_at 	    = models.DateTimeField(auto_now_add=True)
    updated_at 	    = models.DateTimeField(auto_now_add=True)
    objects         = models.Manager()


class FeedBackStaffs(models.Model):
    id              = models.AutoField(primary_key=True)
    staff_id        = models.ForeignKey(Staff, on_delete=models.CASCADE)
    feedback        = models.TextField()
    feedback_reply  = models.TextField(default='waiting for reply')
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now_add=True)
    objects         = models.Manager()


# A Notification for students model
class NotificationStudent(models.Model):
	id 				= models.AutoField(primary_key=True)
	student_id      = models.ForeignKey(Students, on_delete=models.CASCADE)
	message   		= models.TextField()
	is_read 		= models.BooleanField(default=False)
	created_at      = models.DateTimeField(auto_now_add=True)
	updated_at      = models.DateTimeField(auto_now_add=True)
	objects         = models.Manager()




class NotificationStaff(models.Model):
    id          = models.AutoField(primary_key=True)
    staff_id    = models.ForeignKey(Staff, on_delete=models.CASCADE)
    message     = models.TextField()
    is_read     = models.BooleanField(default=False) 
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now_add=True)
    objects     = models.Manager()



class StudentResult(models.Model):
    id                        = models.AutoField(primary_key=True)
    student_id                = models.ForeignKey(Students,on_delete=models.CASCADE)
    subject_id                = models.ForeignKey(Subjects,on_delete=models.CASCADE)
    subject_exam_marks        = models.FloatField(default=0)
    subject_assignment_marks  = models.FloatField(default=0)
    created_at                = models.DateField(auto_now_add=True)
    updated_at                = models.DateField(auto_now_add=True)
    objects                   = models.Manager()


class OnlineClassRoom(models.Model):
    id              = models.AutoField(primary_key=True)
    room_name       = models.CharField(max_length=255)
    room_pwd        = models.CharField(max_length=255)
    subject         = models.ForeignKey(Subjects,on_delete=models.CASCADE)
    session_years   = models.ForeignKey(SessionYearModel,on_delete=models.CASCADE)
    started_by      = models.ForeignKey(Staff,on_delete=models.CASCADE)
    is_active       = models.BooleanField(default=True)
    created_on      = models.DateTimeField(auto_now_add=True)
    objects         = models.Manager()


@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
	if created:
		if instance.user_type == 1:
			AdminHOD.objects.create(admin=instance)
		if instance.user_type == 2:
			Staff.objects.create(admin=instance)
		if instance.user_type == 3:
			Students.objects.create(admin=instance, course_id=Courses.objects.get(id=1),session_year_id= SessionYearModel.objects.get(id=1) ,address="", profile_pic="", gender="")

@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
	if instance.user_type == 1:
		instance.adminhod.save()
	if instance.user_type == 2:
		instance.staff.save()
	if instance.user_type == 3:
		instance.students.save()

