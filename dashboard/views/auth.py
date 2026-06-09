from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from dashboard.decorators import dashboard_login_required
from dashboard.forms import AdminLoginForm
from dashboard.models import AdminProfile


class AdminLoginView(LoginView):
    template_name = 'dashboard/login.html'
    authentication_form = AdminLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy('dashboard:home')

    def form_valid(self, form):
        user = form.get_user()
        if not (user.is_staff or user.is_superuser):
            form.add_error(
                None,
                'You do not have permission to access the custom dashboard. '
                'Contact a super admin to enable staff access.',
            )
            return self.form_invalid(form)

        AdminProfile.objects.get_or_create(
            user=user,
            defaults={
                'role': AdminProfile.Role.SUPER_ADMIN if user.is_superuser else AdminProfile.Role.ADMIN,
                'is_active': True,
            },
        )

        return super().form_valid(form)


@require_POST
@dashboard_login_required
def admin_logout(request):
    logout(request)
    return redirect('dashboard:login')
