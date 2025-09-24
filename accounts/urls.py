from django.urls import path
from .views import *

urlpatterns = [
    path("register/", register_user, name="register"),
    path("login/", login_view, name="login"),
    path("logout/", logout_user, name="logout"),
    path("change-password/",change_password, name="change_password"),
    path("reset-password/", reset_password, name="reset_password"),
     path("send-otp/", send_otp, name="send_otp"),
    path("verify-otp/", verify_otp, name="verify_otp"),
    path("profile/", get_profile, name="get_profile"),
    path("profile/update/", update_profile, name="update_profile"),
]
