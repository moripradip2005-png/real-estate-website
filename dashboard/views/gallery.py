from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DeleteView, ListView

from dashboard.forms import ProjectImageForm
from dashboard.mixins import AjaxResponseMixin, DashboardMixin
from projects.models import Project, ProjectImage


class GalleryListView(DashboardMixin, ListView):
    model = ProjectImage
    template_name = 'dashboard/gallery/list.html'
    context_object_name = 'images'
    paginate_by = 20

    def get_queryset(self):
        qs = ProjectImage.objects.select_related('project').all()
        project_id = self.request.GET.get('project')
        if project_id:
            qs = qs.filter(project_id=project_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['projects'] = Project.objects.all()
        context['current_project'] = self.request.GET.get('project', '')
        context['upload_form'] = ProjectImageForm()
        return context


class GalleryUploadView(DashboardMixin, AjaxResponseMixin, View):
    def post(self, request):
        form = ProjectImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save()
            return self.json_success('Image uploaded successfully.', {
                'id': image.pk,
                'url': image.image.url,
                'caption': image.caption,
            })
        return self.json_error('Upload failed', form.errors)


class GalleryDeleteView(DashboardMixin, AjaxResponseMixin, DeleteView):
    model = ProjectImage
    success_url = reverse_lazy('dashboard:gallery_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Image deleted successfully.')
        return super().post(request, *args, **kwargs)


class GalleryReorderView(DashboardMixin, AjaxResponseMixin, View):
    def post(self, request):
        order_data = request.POST.getlist('order[]')
        if not order_data:
            import json
            try:
                order_data = json.loads(request.body).get('order', [])
            except Exception:
                order_data = []

        for index, image_id in enumerate(order_data):
            ProjectImage.objects.filter(pk=image_id).update(order=index)

        return self.json_success('Gallery order updated.')
