from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.utils import OperationalError
from django.http import JsonResponse
from django.shortcuts import redirect

from dashboard.models import AdminProfile


class DashboardMixin(LoginRequiredMixin):
    login_url = 'dashboard:login'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_staff:
            return redirect('dashboard:login')
        try:
            profile = request.user.admin_profile
            if not profile.is_active:
                return redirect('dashboard:login')
        except (AdminProfile.DoesNotExist, OperationalError):
            AdminProfile.objects.get_or_create(
                user=request.user,
                defaults={
                    'role': AdminProfile.Role.SUPER_ADMIN if request.user.is_superuser else AdminProfile.Role.ADMIN,
                    'is_active': True,
                },
            )
        return super().dispatch(request, *args, **kwargs)


class SuperAdminRequiredMixin(DashboardMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_staff:
            return redirect(self.login_url)
        try:
            profile = request.user.admin_profile
            if not profile.is_active or not profile.can_manage_users:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': 'Permission denied'}, status=403)
                return redirect('dashboard:home')
        except Exception:
            return redirect('dashboard:home')
        return super(DashboardMixin, self).dispatch(request, *args, **kwargs)


class AjaxResponseMixin:
    def json_success(self, message='Success', data=None, status=200):
        payload = {'success': True, 'message': message}
        if data:
            payload.update(data)
        return JsonResponse(payload, status=status)

    def json_error(self, message='Error', errors=None, status=400):
        payload = {'success': False, 'message': message}
        if errors:
            payload['errors'] = errors
        return JsonResponse(payload, status=status)
