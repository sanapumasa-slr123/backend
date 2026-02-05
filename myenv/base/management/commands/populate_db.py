from django.core.management.base import BaseCommand
from base.models import CustomUser, Project, Task
from datetime import datetime, timedelta


class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **options):
        # Create admin user
        admin, created = CustomUser.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@clickup.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'role': 'ADMIN',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('✓ Created admin user'))
        else:
            self.stdout.write(self.style.WARNING('✗ Admin user already exists'))

        # Create manager users
        manager_names = [('John', 'Doe'), ('Jane', 'Smith')]
        managers = []
        for first, last in manager_names:
            manager, created = CustomUser.objects.get_or_create(
                username=first.lower(),
                defaults={
                    'email': f'{first.lower()}@clickup.com',
                    'first_name': first,
                    'last_name': last,
                    'role': 'MANAGER'
                }
            )
            if created:
                manager.set_password('manager123')
                manager.save()
            managers.append(manager)
        self.stdout.write(self.style.SUCCESS(f'✓ Created/Retrieved {len(managers)} manager users'))

        # Create regular users
        user_names = [('Alice', 'Johnson'), ('Bob', 'Wilson'), ('Charlie', 'Brown')]
        users = []
        for first, last in user_names:
            user, created = CustomUser.objects.get_or_create(
                username=first.lower(),
                defaults={
                    'email': f'{first.lower()}@clickup.com',
                    'first_name': first,
                    'last_name': last,
                    'role': 'USER'
                }
            )
            if created:
                user.set_password('user123')
                user.save()
            users.append(user)
        self.stdout.write(self.style.SUCCESS(f'✓ Created/Retrieved {len(users)} regular users'))

        # Create sample projects
        today = datetime.now().date()
        projects_data = [
            {
                'project_name': 'Website Redesign',
                'project_description': 'Complete redesign of company website',
                'assigned_to': managers[0],
                'start_date': today,
                'end_date': today + timedelta(days=30)
            },
            {
                'project_name': 'Mobile App Development',
                'project_description': 'Develop mobile app for iOS and Android',
                'assigned_to': managers[1],
                'start_date': today + timedelta(days=5),
                'end_date': today + timedelta(days=60)
            },
        ]

        for proj_data in projects_data:
            project, created = Project.objects.get_or_create(
                project_name=proj_data['project_name'],
                defaults={**proj_data, 'status': 'IN_PROGRESS' if proj_data['start_date'] == today else 'CREATED'}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"✓ Created project: {project.project_name}"))

        # Create sample tasks
        projects = Project.objects.all()
        task_names = ['Task 1', 'Task 2', 'Task 3']
        
        for project in projects:
            for i, task_name in enumerate(task_names):
                task, created = Task.objects.get_or_create(
                    task_name=f"{project.project_name} - {task_name}",
                    project=project,
                    defaults={
                        'task_description': f'Description for {task_name}',
                        'user_assigned': users[i % len(users)],
                        'start_date': project.start_date + timedelta(days=i),
                        'end_date': project.start_date + timedelta(days=i+5),
                        'status': 'IN_PROGRESS'
                    }
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f"✓ Created task: {task.task_name}"))

        self.stdout.write(self.style.SUCCESS('✓ Database populated successfully!'))
