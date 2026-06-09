from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Blog,
    ContactMessage,
    Director,
    HeroSlider,
    Project,
    ProjectImage,
    ProjectInquiry,
    SiteSettings,
    Testimonial,
)


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 3


@admin.register(Director)
class DirectorAdmin(admin.ModelAdmin):
    list_display = ['name', 'designation', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    search_fields = ['name', 'designation']


@admin.register(HeroSlider)
class HeroSliderAdmin(admin.ModelAdmin):
    list_display = ['image_preview', 'title', 'is_active', 'display_order', 'created_at']
    list_filter = ['is_active']
    list_editable = ['is_active', 'display_order']
    search_fields = ['title', 'subtitle']
    ordering = ['display_order']

    @admin.display(description='Preview')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:50px;width:90px;object-fit:cover;border-radius:6px;" />',
                obj.image.url,
            )
        return '—'


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'city', 'is_featured', 'is_active', 'created_at']
    list_filter = ['status', 'city', 'is_featured', 'is_active']
    search_fields = ['title', 'location', 'city']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ProjectImageInline]


@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ['image_preview', 'project', 'caption', 'order']
    list_filter = ['project']
    list_editable = ['order']

    @admin.display(description='Preview')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:45px;width:70px;object-fit:cover;border-radius:4px;" />',
                obj.image.url,
            )
        return '—'


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['name', 'rating', 'is_active', 'order']
    list_filter = ['is_active', 'rating']
    list_editable = ['is_active', 'order']


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_published', 'created_at']
    list_filter = ['is_published']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'content']


@admin.register(ProjectInquiry)
class ProjectInquiryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'project', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'phone']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read']


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.site_header = 'UNIC PROPERTY MANAGEMENT - Django Admin'
admin.site.site_title = 'Django Admin'
admin.site.index_title = 'Site Administration'
