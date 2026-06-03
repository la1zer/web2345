from import_export import resources

from .models import MembershipPlan


class MembershipPlanResource(resources.ModelResource):
    class Meta:
        model = MembershipPlan
        fields = ('id', 'title', 'club__name', 'price', 'duration_days', 'status')
        export_order = fields
