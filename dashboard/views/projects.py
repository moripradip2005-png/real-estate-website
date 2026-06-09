from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from dashboard.forms import ProjectForm
from dashboard.mixins import AjaxResponseMixin, DashboardMixin
from projects.models import Project, ProjectImage


class ProjectListView(DashboardMixin, ListView):
    model = Project
    template_name = 'dashboard/projects/list.html'
    context_object_name = 'projects'
    paginate_by = 10

    def get_queryset(self):
        qs = Project.objects.all()
        status = self.request.GET.get('status')
        search = self.request.GET.get('q')
        if status:
            qs = qs.filter(status=status)
        if search:
            qs = qs.filter(title__icontains=search)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = Project.Status.choices
        context['current_status'] = self.request.GET.get('status', '')
        context['search_query'] = self.request.GET.get('q', '')
        return context


class ProjectCreateView(DashboardMixin, AjaxResponseMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'dashboard/projects/form.html'
    success_url = reverse_lazy('dashboard:project_list')

    def form_valid(self, form):
        self.object = form.save()
        self._save_gallery_images()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Project created successfully.', {
                'redirect': reverse_lazy('dashboard:project_list'),
            })
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors.as_json())
        return super().form_invalid(form)

    def _save_gallery_images(self):
        images = self.request.FILES.getlist('gallery_images')
        for i, image in enumerate(images):
            ProjectImage.objects.create(project=self.object, image=image, order=i)


class ProjectUpdateView(DashboardMixin, AjaxResponseMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'dashboard/projects/form.html'
    success_url = reverse_lazy('dashboard:project_list')

    def form_valid(self, form):
        self.object = form.save()
        self._save_gallery_images()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Project updated successfully.', {
                'redirect': str(self.success_url),
            })
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors.as_json())
        return super().form_invalid(form)

    def _save_gallery_images(self):
        images = self.request.FILES.getlist('gallery_images')
        if not images:
            return
        start_order = self.object.images.count()
        for i, image in enumerate(images):
            ProjectImage.objects.create(
                project=self.object, image=image, order=start_order + i
            )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['gallery_images'] = self.object.images.all()
        return context


class ProjectDeleteView(DashboardMixin, AjaxResponseMixin, DeleteView):
    model = Project
    success_url = reverse_lazy('dashboard:project_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        title = self.object.title
        self.object.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success(f'Project "{title}" deleted successfully.')
        return super().post(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        return JsonResponse({'success': False, 'message': 'Method not allowed'}, status=405)
