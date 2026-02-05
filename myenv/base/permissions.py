from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only admin users can access"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'ADMIN'


class IsAdminOrManager(BasePermission):
    """Only admin or manager users can access"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['ADMIN', 'MANAGER']


class IsAdminOrAssignedManager(BasePermission):
    """Admin can see all projects, managers can see assigned projects"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class IsAdminOrAssignedUser(BasePermission):
    """Admin can see all tasks, managers/users can see assigned tasks"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
