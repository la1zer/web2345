from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from simple_history.admin import SimpleHistoryAdmin

from .models import ClientMembership, MembershipPlan
from .resources import MembershipPlanResource


@admin.register(MembershipPlan)
class MembershipPlanAdmin(ImportExportModelAdmin, SimpleHistoryAdmin):
    list_display = ('title', 'club', 'price', 'duration_days', 'status')
    list_filter = ('status', 'club')
    search_fields = ('title', 'club__name')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')
    resource_classes = [MembershipPlanResource]


@admin.register(ClientMembership)
class ClientMembershipAdmin(SimpleHistoryAdmin):
    list_display = ('user', 'membership_plan', 'start_date', 'end_date', 'remaining_visits', 'is_active')
    list_filter = ('is_active', 'membership_plan__club')
    search_fields = ('user__username', 'membership_plan__title')
    readonly_fields = ('created_at', 'updated_at')
    resource_classes = [MembershipPlanResource]
    raw_id_fields = ('user',)
