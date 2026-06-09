from django.urls import path

from dashboard.views import (
    AdminLoginView,
    BlogCreateView,
    BlogDeleteView,
    BlogListView,
    BlogUpdateView,
    DashboardHomeView,
    GalleryDeleteView,
    GalleryListView,
    GalleryReorderView,
    GalleryUploadView,
    InquiryDeleteView,
    InquiryListView,
    InquiryToggleReadView,
    ProjectCreateView,
    ProjectDeleteView,
    ProjectListView,
    ProjectUpdateView,
    SEOSettingsView,
    SliderCreateView,
    SliderDeleteView,
    SliderListView,
    SliderReorderView,
    SliderUpdateView,
    TestimonialCreateView,
    TestimonialDeleteView,
    TestimonialListView,
    TestimonialUpdateView,
    UserCreateView,
    UserDeleteView,
    UserListView,
    UserUpdateView,
    admin_logout,
    chart_data_api,
)

app_name = 'dashboard'

urlpatterns = [
    path('admin-login/', AdminLoginView.as_view(), name='login'),
    path('dashboard/logout/', admin_logout, name='logout'),
    path('dashboard/', DashboardHomeView.as_view(), name='home'),
    path('dashboard/api/charts/', chart_data_api, name='chart_data'),

    # Hero Sliders
    path('dashboard/sliders/', SliderListView.as_view(), name='slider_list'),
    path('dashboard/sliders/add/', SliderCreateView.as_view(), name='slider_add'),
    path('dashboard/sliders/<int:pk>/edit/', SliderUpdateView.as_view(), name='slider_edit'),
    path('dashboard/sliders/<int:pk>/delete/', SliderDeleteView.as_view(), name='slider_delete'),
    path('dashboard/sliders/reorder/', SliderReorderView.as_view(), name='slider_reorder'),

    # Projects
    path('dashboard/projects/', ProjectListView.as_view(), name='project_list'),
    path('dashboard/projects/add/', ProjectCreateView.as_view(), name='project_add'),
    path('dashboard/projects/<int:pk>/edit/', ProjectUpdateView.as_view(), name='project_edit'),
    path('dashboard/projects/<int:pk>/delete/', ProjectDeleteView.as_view(), name='project_delete'),

    # Inquiries
    path('dashboard/inquiries/', InquiryListView.as_view(), name='inquiry_list'),
    path('dashboard/inquiries/<int:pk>/toggle-read/', InquiryToggleReadView.as_view(), name='inquiry_toggle_read'),
    path('dashboard/inquiries/<int:pk>/delete/', InquiryDeleteView.as_view(), name='inquiry_delete'),

    # Gallery
    path('dashboard/gallery/', GalleryListView.as_view(), name='gallery_list'),
    path('dashboard/gallery/upload/', GalleryUploadView.as_view(), name='gallery_upload'),
    path('dashboard/gallery/<int:pk>/delete/', GalleryDeleteView.as_view(), name='gallery_delete'),
    path('dashboard/gallery/reorder/', GalleryReorderView.as_view(), name='gallery_reorder'),

    # Testimonials
    path('dashboard/testimonials/', TestimonialListView.as_view(), name='testimonial_list'),
    path('dashboard/testimonials/add/', TestimonialCreateView.as_view(), name='testimonial_add'),
    path('dashboard/testimonials/<int:pk>/edit/', TestimonialUpdateView.as_view(), name='testimonial_edit'),
    path('dashboard/testimonials/<int:pk>/delete/', TestimonialDeleteView.as_view(), name='testimonial_delete'),

    # Blogs
    path('dashboard/blogs/', BlogListView.as_view(), name='blog_list'),
    path('dashboard/blogs/add/', BlogCreateView.as_view(), name='blog_add'),
    path('dashboard/blogs/<int:pk>/edit/', BlogUpdateView.as_view(), name='blog_edit'),
    path('dashboard/blogs/<int:pk>/delete/', BlogDeleteView.as_view(), name='blog_delete'),

    # SEO
    path('dashboard/seo/', SEOSettingsView.as_view(), name='seo_settings'),

    # Users
    path('dashboard/users/', UserListView.as_view(), name='user_list'),
    path('dashboard/users/add/', UserCreateView.as_view(), name='user_add'),
    path('dashboard/users/<int:pk>/edit/', UserUpdateView.as_view(), name='user_edit'),
    path('dashboard/users/<int:pk>/delete/', UserDeleteView.as_view(), name='user_delete'),
]
