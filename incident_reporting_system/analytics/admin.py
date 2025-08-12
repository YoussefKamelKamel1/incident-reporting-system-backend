from django.contrib import admin
from django.urls import path
from django.template.response import TemplateResponse
from .models import DashboardHook
import requests
import os

SERVICE_TOKEN = os.getenv("SERVICE_JWT_TOKEN")

class AnalysisAdminView(admin.ModelAdmin):
    def changelist_view(self, request, extra_context=None):
        return self.dashboard_view(request)

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('dashboard/', self.admin_site.admin_view(self.dashboard_view), name='analysis-dashboard'),
        ]
        return custom_urls + urls

    def dashboard_view(self, request):
    # Replace with your actual login credentials
        email = "youssefkamelkamel67@gmail.com"
        password = "admin"

        # URL of the token endpoint
        login_url = request.build_absolute_uri("/api/users/auth/login/")

        # Get the token dynamically
        try:
            auth_response = requests.post(login_url, data={"email": email, "password": password})
            auth_response.raise_for_status()
            access_token = auth_response.json().get("access")
        except Exception as e:
            return TemplateResponse(request, "admin/analysis_dashboard.html", {"error": f"Auth failed: {str(e)}"})

        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        endpoints = {
            "incident_type_distribution": "/api/analysis/incident_type_distribution/",
            "severity_distribution": "/api/analysis/severity_distribution/",
            "status_distribution": "/api/analysis/status_distribution/",
            "score_averages": "/api/analysis/score_averages/",
            "task_completion_rate": "/api/analysis/task_completion_rate/",
            "top_incident_types": "/api/analysis/top_incident_types/",
            "handler_performance": "/api/analysis/handler_performance/",
            "assignment_load": "/api/analysis/assignment_load/"
        }

        context_data = {}
        for name, endpoint in endpoints.items():
            try:
                full_url = request.build_absolute_uri(endpoint)
                response = requests.get(full_url, headers=headers)
                response.raise_for_status()
                context_data[name] = response.json()
            except Exception as e:
                context_data[name] = {"error": str(e)}

        return TemplateResponse(request, "admin/analysis_dashboard.html", context_data)


admin.site.register(DashboardHook, AnalysisAdminView)
