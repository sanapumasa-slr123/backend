from django.urls import path
from base.views import (
    UserListView, UserCreateView,
    ProjectListView, ProjectDetailView, ProjectCreateView,
    ProjectUpdateView, ProjectDeleteView,
    TaskCreateView, TaskUpdateView, TaskDeleteView
)
from base.utils_views import APIRootView, StatusOptionsView, RoleOptionsView, HealthCheckView

urlpatterns = [
    # API Root
    path('', APIRootView.as_view(), name='api-root'),
    
    # Health check
    path('health/', HealthCheckView.as_view(), name='health-check'),
    
    # Options endpoints
    path('options/statuses/', StatusOptionsView.as_view(), name='status-options'),
    path('options/roles/', RoleOptionsView.as_view(), name='role-options'),
    
    # User endpoints
    path('users/', UserListView.as_view(), name='user-list'),
    path('users/create/', UserCreateView.as_view(), name='user-create'),
    
    # Project endpoints
    path('projects/', ProjectListView.as_view(), name='project-list'),
    path('projects/<int:project_id>/', ProjectDetailView.as_view(), name='project-detail'),
    path('projects/<int:project_id>/update/', ProjectUpdateView.as_view(), name='project-update'),
    path('projects/<int:project_id>/delete/', ProjectDeleteView.as_view(), name='project-delete'),
    path('projects/create/', ProjectCreateView.as_view(), name='project-create'),
    
    # Task endpoints
    path('projects/<int:project_id>/task/create/', TaskCreateView.as_view(), name='task-create'),
    path('projects/<int:project_id>/task/<int:task_id>/update/', TaskUpdateView.as_view(), name='task-update'),
    path('projects/<int:project_id>/task/<int:task_id>/delete/', TaskDeleteView.as_view(), name='task-delete'),
]
