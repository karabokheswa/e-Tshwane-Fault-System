from django.contrib import admin
from .models import FaultCategory, FaultReport, FaultUpdate

@admin.register(FaultCategory)
class FaultCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']

@admin.register(FaultReport)
class FaultReportAdmin(admin.ModelAdmin):
    list_display = ['reference_number', 'title', 'category', 'status', 'priority', 'created_at']
    list_filter = ['status', 'priority', 'category', 'created_at']
    search_fields = ['reference_number', 'title', 'reporter_name', 'reporter_email']
    readonly_fields = ['reference_number', 'created_at', 'updated_at']
    fieldsets = (
        ('Reporter Information', {
            'fields': ('reporter_name', 'reporter_email', 'reporter_phone')
        }),
        ('Fault Details', {
            'fields': ('category', 'title', 'description', 'image')
        }),
        ('Location', {
            'fields': ('address', 'latitude', 'longitude')
        }),
        ('Tracking', {
            'fields': ('reference_number', 'status', 'priority', 'assigned_to', 'admin_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'resolved_at')
        }),
    )

@admin.register(FaultUpdate)
class FaultUpdateAdmin(admin.ModelAdmin):
    list_display = ['fault', 'status', 'created_at', 'updated_by']
    list_filter = ['status', 'created_at']