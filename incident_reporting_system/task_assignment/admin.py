from django.contrib import admin
from .models import TaskAssignment  # adjust the import path if needed

@admin.register(TaskAssignment)
class TaskAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        'id', 
        'report', 
        'assigned_to', 
        'priority_score', 
        'assigned_at', 
        'status'
    )
    list_filter = ('status', 'assigned_at')
    search_fields = (
        'report__id', 
        'assigned_to__email'
    )
    ordering = ('-assigned_at',)
    autocomplete_fields = ['assigned_to', 'report']
    readonly_fields = ['assigned_at']

    def has_add_permission(self, request):
        # Optional: Prevent creating task assignments directly from admin
        return True

    def has_change_permission(self, request, obj=None):
        # Optional: Limit what users can change
        return True

    def has_delete_permission(self, request, obj=None):
        return True
