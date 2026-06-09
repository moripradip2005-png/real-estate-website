from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from dashboard.forms import BlogForm
from dashboard.mixins import AjaxResponseMixin, DashboardMixin
from projects.models import Blog


class BlogListView(DashboardMixin, ListView):
    model = Blog
    template_name = 'dashboard/blogs/list.html'
    context_object_name = 'blogs'
    paginate_by = 10

    def get_queryset(self):
        qs = Blog.objects.all()
        search = self.request.GET.get('q')
        if search:
            qs = qs.filter(title__icontains=search)
        return qs


class BlogCreateView(DashboardMixin, AjaxResponseMixin, CreateView):
    model = Blog
    form_class = BlogForm
    template_name = 'dashboard/blogs/form.html'
    success_url = reverse_lazy('dashboard:blog_list')

    def form_valid(self, form):
        self.object = form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Blog created.', {'redirect': str(self.success_url)})
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors)
        return super().form_invalid(form)


class BlogUpdateView(DashboardMixin, AjaxResponseMixin, UpdateView):
    model = Blog
    form_class = BlogForm
    template_name = 'dashboard/blogs/form.html'
    success_url = reverse_lazy('dashboard:blog_list')

    def form_valid(self, form):
        self.object = form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Blog updated.', {'redirect': str(self.success_url)})
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors)
        return super().form_invalid(form)


class BlogDeleteView(DashboardMixin, AjaxResponseMixin, DeleteView):
    model = Blog
    success_url = reverse_lazy('dashboard:blog_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Blog deleted.')
        return super().post(request, *args, **kwargs)
