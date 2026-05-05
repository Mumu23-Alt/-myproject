from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
# urlpatterns = [
#     path('', views.home, name='home'),
#     path('register/', views.register, name='register'),
#     path('login/', views.login_view, name='login'),
#     path('logout/', views.logout_view, name='logout'),
#     path('change-password/', views.change_password, name='change_password'),
#     path('forgot-password/', views.forgot_password, name='forgot_password'),
#     path('reset-password/<str:uid>/<str:token>/', views.reset_password, name='reset_password'),
# ]
urlpatterns = [
path('login/',  auth_views.LoginView.as_view(
template_name='login.html'),  name='login'),
path('logout/', auth_views.LogoutView.as_view(), name='logout'),
path('password-change/', auth_views.PasswordChangeView.as_view(
template_name='change_password.html',
success_url='/'), name='password_change'),
path('password-reset/', auth_views.PasswordResetView.as_view(
template_name='forgot_password.html',
email_template_name='emails/password_reset.txt',
subject_template_name='emails/password_reset_subject.txt',
success_url='/password-reset/done/'), name='password_reset'),
path('password-reset/<uidb64>/<token>/',
auth_views.PasswordResetConfirmView.as_view(
template_name='reset_password.html',
success_url='/login/'), name='password_reset_confirm'),
]