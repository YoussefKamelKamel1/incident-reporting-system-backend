from django.urls import path
from . import views

urlpatterns = [
    path('reports/<int:report_id>/similar/', views.similar_reports, name='similar_reports'),
    path('reports/<int:report_id>/recalc_embedding/', views.recalc_embedding, name='recalc_embedding'),
]
