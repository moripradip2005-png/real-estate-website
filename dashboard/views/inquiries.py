from django.db.models import Q
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DeleteView, ListView

from dashboard.mixins import AjaxResponseMixin, DashboardMixin
from projects.models import ProjectInquiry


class InquiryListView(DashboardMixin, ListView):
    model = ProjectInquiry
    template_name = 'dashboard/inquiries/list.html'
    context_object_name = 'inquiries'
    paginate_by = 15

    def get_queryset(self):
        qs = ProjectInquiry.objects.select_related('project').all()
        search = self.request.GET.get('q')
        status = self.request.GET.get('status')
        project_id = self.request.GET.get('project')

        if search:
            qs = qs.filter(
                Q(name__icontains=search)
                | Q(email__icontains=search)
                | Q(phone__icontains=search)
                | Q(message__icontains=search)
            )
        if status == 'read':
            qs = qs.filter(is_read=True)
        elif status == 'unread':
            qs = qs.filter(is_read=False)
        if project_id:
            qs = qs.filter(project_id=project_id)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        context['current_status'] = self.request.GET.get('status', '')
        context['unread_count'] = ProjectInquiry.objects.filter(is_read=False).count()
        return context


class InquiryToggleReadView(DashboardMixin, AjaxResponseMixin, View):
    def post(self, request, pk):
        inquiry = ProjectInquiry.objects.get(pk=pk)
        inquiry.is_read = not inquiry.is_read
        inquiry.save(update_fields=['is_read'])
        status = 'read' if inquiry.is_read else 'unread'
        return self.json_success(f'Marked as {status}.', {'is_read': inquiry.is_read})


class InquiryDeleteView(DashboardMixin, AjaxResponseMixin, DeleteView):
    model = ProjectInquiry
    success_url = reverse_lazy('dashboard:inquiry_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Inquiry deleted successfully.')
        return super().post(request, *args, **kwargs)
