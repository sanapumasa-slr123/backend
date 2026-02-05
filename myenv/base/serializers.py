from rest_framework import serializers
from base.models import CustomUser, Project, Task
from django.contrib.auth.hashers import make_password


class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'first_name', 'last_name', 'username', 'email', 'role']


class CustomUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username', 'email', 'role', 'password']
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.save()
        return user


class TaskSerializer(serializers.ModelSerializer):
    user_assigned_detail = CustomUserSerializer(source='user_assigned', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'project', 'task_name', 'task_description', 'status',
            'hours_consumed', 'user_assigned', 'user_assigned_detail',
            'start_date', 'end_date', 'created_at', 'updated_at'
        ]


class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            'task_name', 'task_description', 'user_assigned',
            'start_date', 'end_date'
        ]


class ProjectSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)
    assigned_to_detail = CustomUserSerializer(source='assigned_to', read_only=True)
    
    class Meta:
        model = Project
        fields = [
            'id', 'project_name', 'project_description', 'status',
            'hours_consumed', 'assigned_to', 'assigned_to_detail',
            'start_date', 'end_date', 'tasks', 'created_at', 'updated_at'
        ]


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = [
            'project_name', 'project_description', 'assigned_to',
            'start_date', 'end_date'
        ]


class ProjectListSerializer(serializers.ModelSerializer):
    assigned_to_detail = CustomUserSerializer(source='assigned_to', read_only=True)
    task_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Project
        fields = [
            'id', 'project_name', 'project_description', 'status',
            'hours_consumed', 'assigned_to', 'assigned_to_detail',
            'start_date', 'end_date', 'task_count', 'created_at', 'updated_at'
        ]
    
    def get_task_count(self, obj):
        return obj.tasks.count()
