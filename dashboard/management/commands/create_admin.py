from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from dashboard.models import AdminProfile


class Command(BaseCommand):
    help = 'Create a super admin user for the custom dashboard'

    def add_arguments(self, parser):
        parser.add_argument('--username', default='admin')
        parser.add_argument('--email', default='admin@example.com')
        parser.add_argument('--password', default='admin123')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']

        user, created = User.objects.get_or_create(
            username=username,
            defaults={'email': email, 'is_staff': True, 'is_superuser': True},
        )
        if not created:
            user.email = email
            user.is_staff = True
            user.is_superuser = True

        user.set_password(password)
        user.save()

        AdminProfile.objects.update_or_create(
            user=user,
            defaults={'role': AdminProfile.Role.SUPER_ADMIN, 'is_active': True},
        )

        action = 'Created' if created else 'Updated'
        self.stdout.write(self.style.SUCCESS(
            f'{action} admin user "{username}" with password "{password}"'
        ))
        self.stdout.write('Login at: /admin-login/')
