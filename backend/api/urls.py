from django.urls import path
from .views import UploadView, SummaryView, HistoryView, ReportView, RegisterView
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('upload/', UploadView.as_view(), name='upload'),
    path('summary/<int:dataset_id>/', SummaryView.as_view(), name='summary'),
    path('history/', HistoryView.as_view(), name='history'),
    path('report/<int:dataset_id>/', ReportView.as_view(), name='report'),
    path('api-token-auth/', obtain_auth_token, name='api_token_auth'),
]
