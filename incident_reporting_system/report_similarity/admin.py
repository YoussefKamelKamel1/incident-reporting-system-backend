from django.contrib import admin
from .models import ReportEmbedding

@admin.register(ReportEmbedding)
class ReportEmbeddingAdmin(admin.ModelAdmin):
    list_display = ('report',)
    search_fields = ('report__title',)
    autocomplete_fields = ('report',)
