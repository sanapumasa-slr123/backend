from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.db.models import Q

from base.models import CustomUser, Project, Task
from base.serializers import (
    CustomUserSerializer, CustomUserCreateSerializer,
    ProjectSerializer, ProjectCreateSerializer, ProjectListSerializer,
    TaskSerializer, TaskCreateSerializer
)
from base.permissions import IsAdmin, IsAdminOrManager


# ===== USER VIEWS =====

class UserListView(APIView):
    """
    GET: List all users (Admin only)
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        users = CustomUser.objects.all()
        serializer = CustomUserSerializer(users, many=True)
        return Response(serializer.data)


class UserCreateView(APIView):
    """
    POST: Create a new user (Admin only)
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def post(self, request):
        serializer = CustomUserCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'message': 'User created successfully', 'data': CustomUserSerializer(serializer.instance).data},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===== PROJECT VIEWS =====

class ProjectListView(APIView):
    """
    GET: List projects based on user role
    - Admin: See all projects
    - Manager: See only assigned projects
    - User: See projects linked through assigned tasks
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        if user.role == 'ADMIN':
            # Admin sees all projects
            projects = Project.objects.all()
        elif user.role == 'MANAGER':
            # Manager sees only assigned projects
            projects = Project.objects.filter(assigned_to=user)
        else:  # USER
            # User sees projects linked through their assigned tasks
            user_tasks = Task.objects.filter(user_assigned=user)
            project_ids = user_tasks.values_list('project_id', flat=True).distinct()
            projects = Project.objects.filter(id__in=project_ids)
        
        # Apply search and filter
        search_query = request.query_params.get('search', None)
        status_filter = request.query_params.get('status', None)
        
        if search_query:
            projects = projects.filter(
                Q(project_name__icontains=search_query) |
                Q(project_description__icontains=search_query)
            )
        
        if status_filter:
            projects = projects.filter(status=status_filter.upper())
        
        serializer = ProjectListSerializer(projects, many=True)
        return Response(serializer.data)


class ProjectDetailView(APIView):
    """
    GET: Get project details with all tasks (RBAC enforced)
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, project_id):
        project = get_object_or_404(Project, id=project_id)
        user = request.user
        
        # Check if user has permission to view this project
        if not self._user_can_view_project(user, project):
            return Response(
                {'error': 'You do not have permission to view this project'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProjectSerializer(project)
        return Response(serializer.data)
    
    def _user_can_view_project(self, user, project):
        if user.role == 'ADMIN':
            return True
        elif user.role == 'MANAGER':
            return project.assigned_to == user
        else:  # USER
            return Task.objects.filter(project=project, user_assigned=user).exists()


class ProjectCreateView(APIView):
    """
    POST: Create a new project (Admin only)
    Status is set based on start_date:
    - If start_date is today: 'IN_PROGRESS'
    - Otherwise: 'CREATED'
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def post(self, request):
        serializer = ProjectCreateSerializer(data=request.data)
        if serializer.is_valid():
            # Determine status based on start_date
            start_date = serializer.validated_data['start_date']
            today = timezone.now().date()
            status_value = 'IN_PROGRESS' if start_date == today else 'CREATED'
            
            project = serializer.save(status=status_value)
            return Response(
                {'message': 'Project created successfully', 'data': ProjectSerializer(project).data},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===== TASK VIEWS =====

class TaskCreateView(APIView):
    """
    POST: Create a new task for a project (Admin and Manager only)
    Status is set based on start_date:
    - If start_date is today: 'IN_PROGRESS'
    - Otherwise: 'CREATED'
    
    When assigning as Manager: can only assign to users with 'USER' role
    When assigning as Admin: can assign to both managers and users
    """
    permission_classes = [IsAuthenticated, IsAdminOrManager]
    
    def post(self, request, project_id):
        project = get_object_or_404(Project, id=project_id)
        user = request.user
        
        # Check if user has permission to create tasks in this project
        if not self._user_can_create_task(user, project):
            return Response(
                {'error': 'You do not have permission to create tasks in this project'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = TaskCreateSerializer(data=request.data)
        if serializer.is_valid():
            # Validate user assignment
            assigned_user = serializer.validated_data.get('user_assigned')
            if assigned_user and not self._can_assign_user(user, assigned_user):
                return Response(
                    {'error': 'You do not have permission to assign this user'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Determine status based on start_date
            start_date = serializer.validated_data['start_date']
            today = timezone.now().date()
            status_value = 'IN_PROGRESS' if start_date == today else 'CREATED'
            
            task = serializer.save(project=project, status=status_value)
            return Response(
                {'message': 'Task created successfully', 'data': TaskSerializer(task).data},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def _user_can_create_task(self, user, project):
        if user.role == 'ADMIN':
            return True
        elif user.role == 'MANAGER':
            return project.assigned_to == user
        return False
    
    def _can_assign_user(self, assigner, assignee):
        if assigner.role == 'ADMIN':
            # Admin can assign to both manager and user
            return assignee.role in ['MANAGER', 'USER']
        elif assigner.role == 'MANAGER':
            # Manager can only assign to users
            return assignee.role == 'USER'
        return False


# ===== PROJECT UPDATE & DELETE VIEWS =====

class ProjectUpdateView(APIView):
    """
    PUT: Update project details (Admin only)
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def put(self, request, project_id):
        project = get_object_or_404(Project, id=project_id)
        
        # Update allowed fields
        if 'project_name' in request.data:
            project.project_name = request.data['project_name']
        if 'project_description' in request.data:
            project.project_description = request.data['project_description']
        if 'assigned_to' in request.data:
            assigned_to = get_object_or_404(CustomUser, id=request.data['assigned_to'])
            if assigned_to.role != 'MANAGER':
                return Response(
                    {'error': 'Can only assign projects to managers'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            project.assigned_to = assigned_to
        if 'status' in request.data:
            if request.data['status'] not in ['CREATED', 'IN_PROGRESS', 'OVERDUE', 'COMPLETED']:
                return Response(
                    {'error': 'Invalid status'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            project.status = request.data['status']
        if 'start_date' in request.data:
            project.start_date = request.data['start_date']
        if 'end_date' in request.data:
            project.end_date = request.data['end_date']
        
        project.save()
        return Response(
            {'message': 'Project updated successfully', 'data': ProjectSerializer(project).data},
            status=status.HTTP_200_OK
        )


class ProjectDeleteView(APIView):
    """
    DELETE: Delete a project (Admin only)
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def delete(self, request, project_id):
        project = get_object_or_404(Project, id=project_id)
        project_name = project.project_name
        project.delete()
        
        return Response(
            {'message': f'Project "{project_name}" deleted successfully'},
            status=status.HTTP_200_OK
        )


# ===== TASK UPDATE & DELETE VIEWS =====

class TaskUpdateView(APIView):
    """
    PUT: Update task details (Admin and assigned Manager)
    """
    permission_classes = [IsAuthenticated, IsAdminOrManager]
    
    def put(self, request, project_id, task_id):
        project = get_object_or_404(Project, id=project_id)
        task = get_object_or_404(Task, id=task_id, project=project)
        user = request.user
        
        # Check permission to update
        if not self._can_update_task(user, project, task):
            return Response(
                {'error': 'You do not have permission to update this task'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Update allowed fields
        if 'task_name' in request.data:
            task.task_name = request.data['task_name']
        if 'task_description' in request.data:
            task.task_description = request.data['task_description']
        if 'status' in request.data:
            if request.data['status'] not in ['CREATED', 'IN_PROGRESS', 'OVERDUE', 'COMPLETED']:
                return Response(
                    {'error': 'Invalid status'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            task.status = request.data['status']
        if 'user_assigned' in request.data:
            assigned_user = get_object_or_404(CustomUser, id=request.data['user_assigned'])
            if not self._can_assign_user(user, assigned_user):
                return Response(
                    {'error': 'You do not have permission to assign this user'},
                    status=status.HTTP_403_FORBIDDEN
                )
            task.user_assigned = assigned_user
        if 'start_date' in request.data:
            task.start_date = request.data['start_date']
        if 'end_date' in request.data:
            task.end_date = request.data['end_date']
        
        task.save()
        return Response(
            {'message': 'Task updated successfully', 'data': TaskSerializer(task).data},
            status=status.HTTP_200_OK
        )
    
    def _can_update_task(self, user, project, task):
        if user.role == 'ADMIN':
            return True
        elif user.role == 'MANAGER':
            return project.assigned_to == user
        return False
    
    def _can_assign_user(self, assigner, assignee):
        if assigner.role == 'ADMIN':
            return assignee.role in ['MANAGER', 'USER']
        elif assigner.role == 'MANAGER':
            return assignee.role == 'USER'
        return False


class TaskDeleteView(APIView):
    """
    DELETE: Delete a task (Admin and assigned Manager)
    """
    permission_classes = [IsAuthenticated, IsAdminOrManager]
    
    def delete(self, request, project_id, task_id):
        project = get_object_or_404(Project, id=project_id)
        task = get_object_or_404(Task, id=task_id, project=project)
        user = request.user
        
        # Check permission to delete
        if user.role == 'ADMIN':
            can_delete = True
        elif user.role == 'MANAGER':
            can_delete = project.assigned_to == user
        else:
            can_delete = False
        
        if not can_delete:
            return Response(
                {'error': 'You do not have permission to delete this task'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        task_name = task.task_name
        task.delete()
        
        return Response(
            {'message': f'Task "{task_name}" deleted successfully'},
            status=status.HTTP_200_OK
        )
