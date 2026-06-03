from import_export import resources

from .models import Trainer


class TrainerResource(resources.ModelResource):
    class Meta:
        model = Trainer
        fields = (
            "id",
            "full_name",
            "club__name",
            "specialization",
            "experience_years",
            "level",
            "rating",
            "is_active",
            "created_at",
        )
        export_order = fields
