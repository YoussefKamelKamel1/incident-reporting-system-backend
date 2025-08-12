from django.contrib import admin
from .models import (
    IncidentReport, ReportComment, ReportVote,
    AIVerification, HumanReview, Location
)
from django.contrib.auth import get_user_model
import json

# Custom filter to list only incident types that are actually present
class IncidentTypeFilter(admin.SimpleListFilter):
    title = 'Incident Type'
    parameter_name = 'incident_type'

    def lookups(self, request, model_admin):
        distinct_types = model_admin.model.objects.values_list('incident_type', flat=True).distinct()
        choices_dict = dict(IncidentReport.INCIDENT_TYPE_CHOICES)
        return [(type_key, choices_dict.get(type_key, type_key)) for type_key in distinct_types]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(incident_type=self.value())
        return queryset

# Inline for Location
class LocationInline(admin.StackedInline):
    model = Location
    extra = 0
    max_num = 1

class IncidentReportAdmin(admin.ModelAdmin):
    inlines = [LocationInline]

    def display_location(self, obj):
        try:
            if hasattr(obj, "location") and obj.location:
                return f"x: {obj.location.x}, y: {obj.location.y}"
        except Exception:
            return "No location"
        return "No location"

    display_location.short_description = "Location"

    list_display = (
        'title', 'reporter', 'handler', 'incident_type', 'severity', 'status',
        'submitted_at', 'updated_at', 'display_location', 'is_anonymous', 
        'credibility_score', 'serious_score'
    )
    list_filter = (IncidentTypeFilter, 'status', 'severity', 'is_anonymous')
    search_fields = ('title', 'description', 'reporter__username', 'handler__username')
    ordering = ('-submitted_at',)
    list_editable = ('status', 'handler', 'severity', 'incident_type')

    fieldsets = (
        (None, {
            'fields': (
                'title', 'description', 'incident_type', 'severity',
                'status', 'is_anonymous', 'reporter'
            )
        }),
        ('Additional Information', {
            'fields': ('credibility_score', 'serious_score'),
        }),
        ('Attachment', {
            'fields': ('attachment',),
            'classes': ('collapse',),
        }),
    )

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        User = get_user_model()
        
        if 'reporter' in form.base_fields:
            form.base_fields['reporter'].queryset = User.objects.all()
            form.base_fields['reporter'].widget.search_fields = ['username', 'email']

        if 'handler' in form.base_fields:
            form.base_fields['handler'].queryset = User.objects.all()
        
        return form

    def save_model(self, request, obj, form, change):
        if not obj.reporter:
            obj.reporter = request.user
        obj.save()

admin.site.register(IncidentReport, IncidentReportAdmin)

@admin.register(ReportComment)
class ReportCommentAdmin(admin.ModelAdmin):
    list_display = ('report', 'user', 'timestamp', 'comment')
    search_fields = ('report__title', 'user__username', 'comment')
    ordering = ('-timestamp',)

@admin.register(ReportVote)
class ReportVoteAdmin(admin.ModelAdmin):
    list_display = ('report', 'user', 'vote_type', 'voted_at')
    search_fields = ('report__title', 'user__username')
    list_filter = ('vote_type',)

@admin.register(AIVerification)
class AIVerificationAdmin(admin.ModelAdmin):
    list_display = ('submission', 'verdict', 'confidence_score', 'model_version', 'created_at')
    search_fields = ('submission__title', 'model_version')
    list_filter = ('verdict',)

@admin.register(HumanReview)
class HumanReviewAdmin(admin.ModelAdmin):
    list_display = ('ai_verification', 'reviewer', 'verdict', 'reviewed_at')
    search_fields = ('ai_verification__submission__title', 'reviewer__username', 'feedback')
    list_filter = ('verdict',)

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('report', 'x', 'y', 'description')
    search_fields = ('report__title', 'description')
