from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'updated_at')
    search_fields = ('user__username', 'phone', 'city')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user',)
