from django.contrib import admin

from trainers.models import Trainer

from .models import Club


class TrainerInline(admin.TabularInline):
    model = Trainer
    extra = 0
    fields = ('full_name', 'specialization', 'rating', 'is_active')
    show_change_link = True


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'phone', 'is_active', 'active_trainers_count')
    list_filter = ('city', 'is_active')
    search_fields = ('name', 'city', 'address')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    list_display_links = ('name',)
    inlines = [TrainerInline]
