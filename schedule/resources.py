from import_export import resources

from .models import ScheduleSlot


class ScheduleSlotResource(resources.ModelResource):
    class Meta:
        model = ScheduleSlot
        fields = (
            "id",
            "title",
            "club__name",
            "trainer__full_name",
            "category__name",
            "start_at",
            "end_at",
            "hall_name",
            "capacity",
            "booked_count",
            "level",
            "is_active",
        )
        export_order = fields
