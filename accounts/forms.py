from django import forms
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
import logging

class RegisterForm(forms.Form):
    username = forms.CharField(label='用户名', max_length=20, min_length=3,
                               error_messages={'min_length': '用户名至少3个字符', 'max_length': '最多20个字符'})
    email = forms.EmailField(label='邮箱')
    password = forms.CharField(label='密码', min_length=8, widget=forms.PasswordInput,
                               error_messages={'min_length': '密码至少8位'})
    confirm_password = forms.CharField(label='确认密码', widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise ValidationError('用户名已存在')
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise ValidationError('邮箱已被注册')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm = cleaned_data.get('confirm_password')
        if password and confirm and password != confirm:
            self.add_error('confirm_password', '两次输入的密码不一致')
        return cleaned_data


class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if username and password:
            self.user_cache = authenticate(username=username, password=password)
            if self.user_cache is None:
                raise ValidationError('用户名或密码错误')
            if not self.user_cache.is_active:
                raise ValidationError('用户已被禁用')
        return self.cleaned_data

    def get_user(self):
        return self.user_cache


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(label='当前密码', widget=forms.PasswordInput)
    new_password = forms.CharField(label='新密码', min_length=8, widget=forms.PasswordInput,                                 error_messages={'min_length': '新密码至少8位'})
    confirm_password = forms.CharField(label='确认新密码', widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        old_password = self.cleaned_data.get('old_password')
        if self.user and not self.user.check_password(old_password):
            raise ValidationError("当前密码输入错误")
        return old_password

    def clean(self):
        cleaned_data = super().clean()
        new = cleaned_data.get("new_password")
        confirm = cleaned_data.get("confirm_password")
        old = cleaned_data.get("old_password")

        if new and confirm and new != confirm:
            self.add_error('confirm_password', "两次输入的新密码不一致")
        if old and new and old == new:
            self.add_error('new_password', "新密码不能与旧密码相同")
        return cleaned_data


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(label='注册邮箱')

    def send_reset_email(self, request):
        email = self.cleaned_data['email']
        user = User.objects.filter(email=email).first()

        if user:
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))

            reset_link = request.build_absolute_uri(f'/reset-password/{uid}/{token}/')

            send_mail(
                '重置密码',
                f'请点击链接重置密码：\n\n{reset_link}\n\n链接有效期1小时',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            logger = logging.getLogger(__name__)
            logger.info("password_reset_email_sent user_id=%s", user.id)
        return True


class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(label='新密码', min_length=8, widget=forms.PasswordInput,
                                   error_messages={'min_length': '密码至少8位'})
    confirm_password = forms.CharField(label='确认新密码', widget=forms.PasswordInput)

    def clean_password(self):
        password = self.cleaned_data["password"]

        try:
            validate_password(password, self.instance if hasattr(self,
                                                             'instance') else None)
        except ValidationError as e:
            raise forms.ValidationError(e.messages)
        return password