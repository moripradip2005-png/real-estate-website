from .auth import AdminLoginView, admin_logout
from .blogs import BlogCreateView, BlogDeleteView, BlogListView, BlogUpdateView
from .gallery import GalleryDeleteView, GalleryListView, GalleryUploadView, GalleryReorderView
from .home import DashboardHomeView, chart_data_api
from .inquiries import InquiryDeleteView, InquiryListView, InquiryToggleReadView
from .projects import ProjectCreateView, ProjectDeleteView, ProjectListView, ProjectUpdateView
from .seo import SEOSettingsView
from .sliders import (
    SliderCreateView,
    SliderDeleteView,
    SliderListView,
    SliderReorderView,
    SliderUpdateView,
)
from .testimonials import (
    TestimonialCreateView,
    TestimonialDeleteView,
    TestimonialListView,
    TestimonialUpdateView,
)
from .users import UserCreateView, UserDeleteView, UserListView, UserUpdateView
