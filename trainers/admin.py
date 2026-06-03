from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from simple_history.admin import SimpleHistoryAdmin

from .models import Trainer
from .resources import TrainerResource


@admin.register(Trainer)
class TrainerAdmin(ImportExportModelAdmin, SimpleHistoryAdmin):
    list_display = ('full_name', 'club', 'specialization', 'level', 'rating_badge', 'is_active')
    list_filter = ('club', 'level', 'is_active')
    search_fields = ('full_name', 'specialization', 'club__name')
    prepopulated_fields = {'slug': ('full_name',)}
    readonly_fields = ('created_at', 'updated_at', 'short_bio')
    list_display_links = ('full_name',)
    raw_id_fields = ('user',)
    resource_classes = [TrainerResource]

    @admin.display(description='Рейтинг')
    def rating_badge(self, obj):
        return f'{obj.rating} / 5'
