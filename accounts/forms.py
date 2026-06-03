from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Email')
    bio = forms.CharField(label='О себе', required=False, widget=forms.Textarea(attrs={'rows': 4}))

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        labels = {'username': 'Логин', 'first_name': 'Имя', 'last_name': 'Фамилия'}
        help_texts = {'username': 'Только буквы, цифры и символы @/./+/-/_'}
        error_messages = {'email': {'required': 'Укажите email.'}}


class ProfileForm(forms.ModelForm):
    extra_note = forms.CharField(
        label='Дополнительный комментарий',
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Напишите пару слов о своих целях...'}),
    )

    class Meta:
        model = Profile
        fields = ['phone', 'birth_date', 'city', 'avatar', 'bio']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'bio': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {'bio': 'Коротко о себе'}
        help_texts = {'avatar': 'Загрузите фотографию профиля'}

    class Media:
        css = {'all': ('css/forms.css',)}

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if phone and len(digits) < 11:
            raise ValidationError('Телефон должен содержать минимум 11 цифр.')
        return phone

    def clean_birth_date(self):
        birth_date = self.cleaned_data['birth_date']
        if birth_date and birth_date > timezone.localdate():
            raise ValidationError('Дата рождения не может быть в будущем.')
        return birth_date


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        labels = {'first_name': 'Имя', 'last_name': 'Фамилия'}
