from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from dashboard.forms import HeroSliderForm
from dashboard.mixins import AjaxResponseMixin, DashboardMixin
from projects.models import HeroSlider


class SliderListView(DashboardMixin, ListView):
    model = HeroSlider
    template_name = 'dashboard/sliders/list.html'
    context_object_name = 'sliders'
    ordering = ['display_order']


class SliderCreateView(DashboardMixin, AjaxResponseMixin, CreateView):
    model = HeroSlider
    form_class = HeroSliderForm
    template_name = 'dashboard/sliders/form.html'
    success_url = reverse_lazy('dashboard:slider_list')

    def form_valid(self, form):
        self.object = form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Slider created.', {'redirect': str(self.success_url)})
        return super().form_valid(form)


class SliderUpdateView(DashboardMixin, AjaxResponseMixin, UpdateView):
    model = HeroSlider
    form_class = HeroSliderForm
    template_name = 'dashboard/sliders/form.html'
    success_url = reverse_lazy('dashboard:slider_list')

    def form_valid(self, form):
        self.object = form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Slider updated.', {'redirect': str(self.success_url)})
        return super().form_valid(form)


class SliderDeleteView(DashboardMixin, AjaxResponseMixin, DeleteView):
    model = HeroSlider
    success_url = reverse_lazy('dashboard:slider_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('Slider deleted.')
        return super().post(request, *args, **kwargs)


class SliderReorderView(DashboardMixin, AjaxResponseMixin, View):
    def post(self, request):
        import json
        try:
            order = json.loads(request.body).get('order', [])
        except Exception:
            order = request.POST.getlist('order[]')

        for index, pk in enumerate(order):
            HeroSlider.objects.filter(pk=pk).update(display_order=index)

        return self.json_success('Slider order updated.')
