from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.reverse import reverse


class APIRootView(APIView):
    """
    GET: API root endpoint that lists all available endpoints
    """
    permission_classes = []  # Allow unauthenticated access
    
    def get(self, request):
        return Response({
            'message': 'ClickUp Replacement API v1',
            'version': '1.0.0',
            'endpoints': {
                'auth': {
                    'token_obtain': request.build_absolute_uri(reverse('token_obtain_pair')),
                    'token_refresh': request.build_absolute_uri(reverse('token_refresh')),
                },
                'users': {
                    'list': request.build_absolute_uri(reverse('user-list')),
                    'create': request.build_absolute_uri(reverse('user-create')),
                },
                'projects': {
                    'list': request.build_absolute_uri(reverse('project-list')),
                    'create': request.build_absolute_uri(reverse('project-create')),
                },
                'options': {
                    'statuses': request.build_absolute_uri(reverse('status-options')),
                    'roles': request.build_absolute_uri(reverse('role-options')),
                },
                'health': request.build_absolute_uri(reverse('health-check')),
            }
        })


class StatusOptionsView(APIView):
    """
    GET: List available status options
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response({
            'statuses': [
                {'value': 'CREATED', 'label': 'Created'},
                {'value': 'IN_PROGRESS', 'label': 'In Progress'},
                {'value': 'OVERDUE', 'label': 'Overdue'},
                {'value': 'COMPLETED', 'label': 'Completed'},
            ]
        })


class RoleOptionsView(APIView):
    """
    GET: List available user roles
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response({
            'roles': [
                {'value': 'ADMIN', 'label': 'Admin'},
                {'value': 'MANAGER', 'label': 'Manager'},
                {'value': 'USER', 'label': 'User'},
            ]
        })


class HealthCheckView(APIView):
    """
    GET: Check API health status
    """
    
    def get(self, request):
        return Response({
            'status': 'healthy',
            'message': 'ClickUp API is running',
            'version': '1.0.0'
        })
