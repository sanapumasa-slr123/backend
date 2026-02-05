from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('MANAGER', 'Manager'),
        ('USER', 'User'),
    ]
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='USER')
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"


class Project(models.Model):
    STATUS_CHOICES = [
        ('CREATED', 'Created'),
        ('IN_PROGRESS', 'In Progress'),
        ('OVERDUE', 'Overdue'),
        ('COMPLETED', 'Completed'),
    ]
    
    project_name = models.CharField(max_length=255)
    project_description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='CREATED')
    hours_consumed = models.IntegerField(default=0)
    start_date = models.DateField()
    end_date = models.DateField()
    assigned_to = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'MANAGER'}, related_name='assigned_projects')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.project_name


class Task(models.Model):
    STATUS_CHOICES = [
        ('CREATED', 'Created'),
        ('IN_PROGRESS', 'In Progress'),
        ('OVERDUE', 'Overdue'),
        ('COMPLETED', 'Completed'),
    ]
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    task_name = models.CharField(max_length=255)
    task_description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='CREATED')
    hours_consumed = models.IntegerField(default=0)
    user_assigned = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'USER'}, related_name='assigned_tasks')
    start_date = models.DateField()
    end_date = models.DateField()
    completed_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.task_name
