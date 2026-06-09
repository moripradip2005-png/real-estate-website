from django.urls import reverse_lazy
from django.views.generic import UpdateView

from dashboard.forms import SEOSettingsForm
from dashboard.mixins import AjaxResponseMixin, DashboardMixin
from projects.models import SiteSettings


class SEOSettingsView(DashboardMixin, AjaxResponseMixin, UpdateView):
    model = SiteSettings
    form_class = SEOSettingsForm
    template_name = 'dashboard/seo/settings.html'
    success_url = reverse_lazy('dashboard:seo_settings')

    def get_object(self, queryset=None):
        return SiteSettings.get_settings()

    def form_valid(self, form):
        self.object = form.save()
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_success('SEO settings saved successfully.')
        return super().form_valid(form)

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self.json_error('Validation failed', form.errors)
        return super().form_invalid(form)
