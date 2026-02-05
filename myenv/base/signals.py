from django.db.models.signals import post_save
from django.dispatch import receiver
from base.models import Task, Project
from django.utils import timezone
from datetime import timedelta


# Flag to prevent signal recursion
_updating_task = False


@receiver(post_save, sender=Task)
def calculate_task_hours_on_completion(sender, instance, created, **kwargs):
    """
    Signal to calculate hours consumed when a task is marked as COMPLETED.
    Hours are calculated from start_date to completion_date.
    This also updates the project's total hours consumed.
    """
    global _updating_task
    
    if _updating_task:
        return
    
    # Check if status changed to COMPLETED
    if instance.status == 'COMPLETED' and not created:
        _updating_task = True
        try:
            # Set completed_date if not already set
            if instance.completed_date is None:
                instance.completed_date = timezone.now().date()
            
            # Calculate hours consumed
            start = instance.start_date
            end = instance.completed_date
            
            # Calculate difference in hours (24 hours per day)
            delta = end - start
            hours_consumed = (delta.days + 1) * 24  # +1 to include both start and end dates
            
            instance.hours_consumed = hours_consumed
            instance.save(update_fields=['hours_consumed', 'completed_date'])
            
            # Update project hours
            update_project_hours(instance.project)
        finally:
            _updating_task = False


def update_project_hours(project):
    """
    Calculate and update the total hours consumed for a project.
    Sums all hours_consumed from completed tasks in the project.
    """
    completed_tasks = project.tasks.filter(status='COMPLETED')
    total_hours = sum(task.hours_consumed for task in completed_tasks)
    
    project.hours_consumed = total_hours
    project.save(update_fields=['hours_consumed'])
