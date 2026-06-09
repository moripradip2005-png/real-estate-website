from django.contrib.auth.models import User
from django.db import transaction
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from dashboard.forms import AdminUserForm
from dashboard.mixins import AjaxResponseMixin, DashboardMixin, SuperAdminRequiredMixin
from dashboard.models import AdminProfile


class UserListView(SuperAdminRequiredMixin, ListView):
    model = User
    template_name = 'dashboard/users/list.html'
    context_object_name = 'users'
    paginate_by = 10

    def get_queryset(self):
        return User.objects.filter(is_staff=True).select_related('admin_profile')


class UserCreateView(SuperAdminRequiredMixin, AjaxResponseMixin, CreateView):
    model = User
    form_class = AdminUserForm
    template_name = 'dashboard/users/form.html'
    success_url = reverse_lazy('dashboard:user_list')

    @transaction.atomic
    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_staff = True
        password = form.cleaned_data.get('password')
        if password:
            user.set_password(password)
        else:
            user.set_password(User.objects.make_random_password())
        user.save()
        AdminProfile.objects.create(
            user=user,
            role=form.cleaned_data['role'],
            phone=form.cleaned_data.get('phone', ''),
        )
        self.object = user
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Admin user created.', {'redirect': str(self.success_url)})
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors)
        return super().form_invalid(form)


class UserUpdateView(SuperAdminRequiredMixin, AjaxResponseMixin, UpdateView):
    model = User
    form_class = AdminUserForm
    template_name = 'dashboard/users/form.html'
    success_url = reverse_lazy('dashboard:user_list')

    @transaction.atomic
    def form_valid(self, form):
        user = form.save(commit=False)
        password = form.cleaned_data.get('password')
        if password:
            user.set_password(password)
        user.save()
        profile, _ = AdminProfile.objects.get_or_create(user=user)
        profile.role = form.cleaned_data['role']
        profile.phone = form.cleaned_data.get('phone', '')
        profile.is_active = user.is_active
        profile.save()
        self.object = user
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('User updated.', {'redirect': str(self.success_url)})
        return super().form_valid(form)

    def get_initial(self):
        initial = super().get_initial()
        try:
            profile = self.object.admin_profile
            initial['role'] = profile.role
            initial['phone'] = profile.phone
        except AdminProfile.DoesNotExist:
            pass
        return initial

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors)
        return super().form_invalid(form)


class UserDeleteView(SuperAdminRequiredMixin, AjaxResponseMixin, DeleteView):
    model = User
    success_url = reverse_lazy('dashboard:user_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object == request.user:
            return self.json_error('You cannot delete your own account.', status=400)
        self.object.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('User deleted.')
        return super().post(request, *args, **kwargs)
