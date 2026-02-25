from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from .models import Students, Staff

def student_data(request):
    """
    Context processor to get the student associated with the logged-in user.
    If the user is authenticated and has a related student, it returns the student object.
    Otherwise, it returns None.
    """
    if request.user.is_authenticated:
        try:
            student = Students.objects.get(admin=request.user)
            return {'student': student}
        except Students.DoesNotExist:
            return {'student': None}
    return {}

def staff_context(request):
    """
    Context processor to get the staff associated with the logged-in user.
    If the user is authenticated and has a related staff object, it returns the staff data.
    Otherwise, it returns an empty dictionary.
    """
    if request.user.is_authenticated:
        try:
            staff = request.user.staff
            return {'staff': staff}
        except Staff.DoesNotExist:
            return {'staff': None}
    return {}
