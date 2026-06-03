from io import BytesIO

from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from simple_history.admin import SimpleHistoryAdmin
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from .models import Booking, ScheduleSlot, TrainingCategory
from .resources import ScheduleSlotResource

FONT_PATHS = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    '/usr/share/fonts/dejavu/DejaVuSans.ttf',
]
for path in FONT_PATHS:
    try:
        pdfmetrics.registerFont(TTFont('DejaVuSans', path))
        break
    except Exception:
        continue


class BookingInline(admin.TabularInline):
    model = Booking
    extra = 0
    fields = ('user', 'status', 'booked_at')
    readonly_fields = ('booked_at',)


@admin.action(description='Сформировать PDF выбранных занятий')
def export_slots_to_pdf(modeladmin, request, queryset):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont('DejaVuSans', 12)
    y = 800
    pdf.drawString(40, y, 'Расписание фитнес-клуба')
    y -= 30
    for slot in queryset.select_related('club', 'trainer', 'category'):
        line = f'{slot.title} | {slot.club.name} | {slot.trainer.full_name} | {slot.start_at:%d.%m.%Y %H:%M}'
        pdf.drawString(40, y, line[:110])
        y -= 20
        if y < 60:
            pdf.showPage()
            pdf.setFont('DejaVuSans', 12)
            y = 800
    pdf.save()
    buffer.seek(0)
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="schedule.pdf"'
    return response


@admin.register(TrainingCategory)
class TrainingCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)


@admin.register(ScheduleSlot)
class ScheduleSlotAdmin(ImportExportModelAdmin, SimpleHistoryAdmin):
    list_display = ('title', 'club', 'trainer', 'category', 'start_at', 'has_free_places')
    list_filter = ('club', 'category', 'trainer', 'level', 'is_active')
    search_fields = ('title', 'trainer__full_name', 'club__name')
    date_hierarchy = 'start_at'
    inlines = [BookingInline]
    readonly_fields = ('created_at', 'updated_at', 'booked_count')
    actions = [export_slots_to_pdf]
    raw_id_fields = ('trainer',)
    resource_classes = [ScheduleSlotResource]


@admin.register(Booking)
class BookingAdmin(SimpleHistoryAdmin):
    list_display = ('user', 'schedule_slot', 'status', 'booked_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'schedule_slot__title')
    readonly_fields = ('booked_at', 'canceled_at')
    raw_id_fields = ('user', 'schedule_slot')
