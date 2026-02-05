from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from base.models import CustomUser, Project, Task


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (('Personal info'), {'fields': ('first_name', 'last_name', 'email')}),
        (('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions', 'role'),
        }),
        (('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'first_name', 'last_name', 'email', 'role'),
        }),
    )
    list_display = ('username', 'first_name', 'last_name', 'email', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('project_name', 'status', 'assigned_to', 'start_date', 'end_date', 'hours_consumed')
    list_filter = ('status', 'assigned_to', 'created_at')
    search_fields = ('project_name', 'project_description')
    readonly_fields = ('hours_consumed', 'created_at', 'updated_at')
    fieldsets = (
        ('Project Information', {
            'fields': ('project_name', 'project_description', 'status')
        }),
        ('Assignment & Dates', {
            'fields': ('assigned_to', 'start_date', 'end_date')
        }),
        ('Hours', {
            'fields': ('hours_consumed',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('task_name', 'project', 'status', 'user_assigned', 'start_date', 'end_date', 'hours_consumed')
    list_filter = ('status', 'project', 'user_assigned', 'created_at')
    search_fields = ('task_name', 'task_description')
    readonly_fields = ('hours_consumed', 'created_at', 'updated_at')
    fieldsets = (
        ('Task Information', {
            'fields': ('project', 'task_name', 'task_description', 'status')
        }),
        ('Assignment & Dates', {
            'fields': ('user_assigned', 'start_date', 'end_date', 'completed_date')
        }),
        ('Hours', {
            'fields': ('hours_consumed',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
