from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import ClientMembership, MembershipPlan


class MembershipPlanForm(forms.ModelForm):
    class Meta:
        model = MembershipPlan
        fields = '__all__'
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class PurchaseMembershipForm(forms.ModelForm):
    class Meta:
        model = ClientMembership
        fields = []

    def save(self, commit=True, user=None, plan=None):
        instance = super().save(commit=False)
        instance.user = user
        instance.membership_plan = plan
        instance.start_date = timezone.localdate()
        instance.end_date = timezone.localdate() + timedelta(days=plan.duration_days)
        instance.remaining_visits = plan.visits_count
        if commit:
            instance.save()
        return instance
