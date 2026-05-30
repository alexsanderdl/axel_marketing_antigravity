from django.contrib import admin
from .models import Meeting

@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ('date', 'lead_source', 'status', 'potential_value', 'closed_value')
    list_filter = ('status', 'lead_source', 'date')
    search_fields = ('notes', 'lead_source')
    date_hierarchy = 'date'
    
    # Customizing the form layout in the admin panel
    fieldsets = (
        ('Meeting Details', {
            'fields': ('date', 'lead_source', 'status')
        }),
        ('Financial Outcome', {
            'fields': ('potential_value', 'closed_value')
        }),
        ('Additional Info', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )
