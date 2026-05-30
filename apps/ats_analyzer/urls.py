from django.urls import path
from . import views

urlpatterns = [
    path('',                        views.ats_analyzer,           name='ats_analyzer'),
    path('results/<int:pk>/',       views.ats_results,            name='ats_results'),
    path('history/',                views.ats_history,            name='ats_history'),
    path('report/<int:pk>/delete/', views.delete_report,          name='delete_report'),
    path('report/<int:pk>/enhance/',views.regenerate_enhancement, name='regenerate_enhancement'),
]
