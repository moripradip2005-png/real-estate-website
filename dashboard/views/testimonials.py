from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from dashboard.forms import TestimonialForm
from dashboard.mixins import AjaxResponseMixin, DashboardMixin
from projects.models import Testimonial


class TestimonialListView(DashboardMixin, ListView):
    model = Testimonial
    template_name = 'dashboard/testimonials/list.html'
    context_object_name = 'testimonials'
    paginate_by = 10


class TestimonialCreateView(DashboardMixin, AjaxResponseMixin, CreateView):
    model = Testimonial
    form_class = TestimonialForm
    template_name = 'dashboard/testimonials/form.html'
    success_url = reverse_lazy('dashboard:testimonial_list')

    def form_valid(self, form):
        self.object = form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Testimonial created.', {
                'redirect': str(self.success_url),
            })
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors)
        return super().form_invalid(form)


class TestimonialUpdateView(DashboardMixin, AjaxResponseMixin, UpdateView):
    model = Testimonial
    form_class = TestimonialForm
    template_name = 'dashboard/testimonials/form.html'
    success_url = reverse_lazy('dashboard:testimonial_list')

    def form_valid(self, form):
        self.object = form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Testimonial updated.', {
                'redirect': str(self.success_url),
            })
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors)
        return super().form_invalid(form)


class TestimonialDeleteView(DashboardMixin, AjaxResponseMixin, DeleteView):
    model = Testimonial
    success_url = reverse_lazy('dashboard:testimonial_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Testimonial deleted.')
        return super().post(request, *args, **kwargs)
