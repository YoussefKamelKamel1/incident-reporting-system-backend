from django.urls import path
from . import views
app_name = "ai"

urlpatterns = [
    # Define your report-related views here
    
    path('ai/auto-complete/', views.ai_auto_complete, name='ai_auto_complete'),
   # path('ai/verification/', views.ai_verfication, name='ai_verfication'),
]