from django import forms
from django.core.exceptions import ValidationError

from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['note']
        labels = {'note': 'Комментарий к записи'}
        widgets = {'note': forms.Textarea(attrs={'rows': 3})}

    def clean_note(self):
        note = self.cleaned_data['note']
        if 'spam' in note.lower():
            raise ValidationError('Комментарий содержит запрещенное слово.')
        return note
