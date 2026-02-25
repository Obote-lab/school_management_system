from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.deprecation import MiddlewareMixin

class LoginCheckMiddleWare(MiddlewareMixin):

    def process_view(self, request, view_func, view_args, view_kwargs):
        modulename = view_func.__module__
        user = request.user

        if user.is_authenticated:
            allowed_modules = {
                "1": ["student_management_app.HodViews", "student_management_app.views", "django.views.static"],
                "2": ["student_management_app.StaffViews", "student_management_app.EditResultVIewClass", "student_management_app.views", "django.views.static"],
                "3": ["student_management_app.StudentViews", "student_management_app.views", "django.views.static"]
            }

            user_allowed_modules = allowed_modules.get(user.user_type, [])

            if modulename not in user_allowed_modules:
                if user.user_type == "1":
                    return HttpResponseRedirect(reverse("admin_home"))
                elif user.user_type == "2":
                    return HttpResponseRedirect(reverse("staff_home"))
                elif user.user_type == "3":
                    return HttpResponseRedirect(reverse("student_home"))
                else:
                    return HttpResponseRedirect(reverse("show_login"))
        
        else:
            if request.path in [reverse("show_login"), reverse("do_login")] or modulename in ["django.contrib.auth.views", "django.contrib.admin.sites", "student_management_app.views"]:
                pass
            else:
                return HttpResponseRedirect(reverse("show_login"))
