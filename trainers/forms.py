from django import forms

from .models import Trainer


class TrainerForm(forms.ModelForm):
    class Meta:
        model = Trainer
        exclude = ['slug', 'created_at', 'updated_at', 'user']
        widgets = {'bio': forms.Textarea(attrs={'rows': 5})}
        help_texts = {'achievements_file': 'Можно прикрепить диплом или сертификат.'}
