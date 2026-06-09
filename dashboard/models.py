from django.contrib.auth.models import User
from django.db import models


class AdminProfile(models.Model):
    class Role(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Admin'
        ADMIN = 'admin', 'Admin'
        EDITOR = 'editor', 'Editor'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EDITOR)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='admin/avatars/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} ({self.get_role_display()})'

    @property
    def can_manage_users(self):
        return self.role == self.Role.SUPER_ADMIN

    @property
    def can_delete(self):
        return self.role in (self.Role.SUPER_ADMIN, self.Role.ADMIN)

    @property
    def can_manage_seo(self):
        return self.role in (self.Role.SUPER_ADMIN, self.Role.ADMIN)
