from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ContactForm, ProjectInquiryForm
from .models import ContactMessage, HeroSlider, Project, ProjectImage, ProjectInquiry, Testimonial
from .utils import send_contact_notification, send_inquiry_notification


def robots_txt(request):
    lines = [
        'User-agent: *',
        'Allow: /',
        'Disallow: /dashboard/',
        'Disallow: /admin-login/',
        '',
        f'Sitemap: {request.build_absolute_uri("/sitemap.xml")}',
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain')


def home(request):
    hero_slides = HeroSlider.objects.filter(is_active=True).only(
        'title', 'subtitle', 'image', 'button_text', 'button_link',
        'secondary_button_text', 'secondary_button_link', 'display_order',
    )
    all_projects = Project.objects.filter(is_active=True).select_related()
    featured_projects = all_projects.filter(is_featured=True)[:6]
    if not featured_projects.exists():
        featured_projects = all_projects[:6]
    gallery_images = ProjectImage.objects.select_related('project').filter(
        project__is_active=True
    )[:12]
    testimonials = Testimonial.objects.filter(is_active=True)[:8]

    upcoming_projects = all_projects.filter(status=Project.Status.UPCOMING)

    context = {
        'hero_slides': hero_slides,
        'all_projects': all_projects,
        'featured_projects': featured_projects,
        'upcoming_projects': upcoming_projects,
        'gallery_images': gallery_images,
        'total_projects': all_projects.count(),
        'testimonials': testimonials,
        'meta_title': 'Home',
        'meta_description': (
            'Discover premium residential and commercial real estate projects '
            'in Ahmedabad, Gujarat by a trusted builder.'
        ),
    }
    return render(request, 'projects/home.html', context)


def gallery(request):
    images = ProjectImage.objects.select_related('project').filter(
        project__is_active=True
    )
    project_id = request.GET.get('project')
    if project_id:
        images = images.filter(project_id=project_id)
    projects = Project.objects.filter(is_active=True)

    context = {
        'images': images,
        'projects': projects,
        'current_project': project_id or '',
        'meta_title': 'Gallery',
        'meta_description': 'Browse our project gallery showcasing premium real estate developments.',
    }
    return render(request, 'projects/gallery.html', context)


RESIDENTIAL_TYPES = [
    Project.PropertyType.APARTMENT,
    Project.PropertyType.VILLA,
    Project.PropertyType.PLOT,
]
COMMERCIAL_TYPES = [
    Project.PropertyType.COMMERCIAL,
    Project.PropertyType.MIXED,
]
PHASE_STATUS_MAP = {
    'ready': Project.Status.COMPLETED,
    'under_construction': Project.Status.ONGOING,
    'upcoming': Project.Status.UPCOMING,
}


def project_list(request):
    projects = Project.objects.filter(is_active=True)
    status = request.GET.get('status', '')
    category = request.GET.get('category', '')
    phase = request.GET.get('phase', '')
    city = request.GET.get('city', '')
    property_type = request.GET.get('type', '')
    search = request.GET.get('q', '')

    if category == 'residential':
        projects = projects.filter(property_type__in=RESIDENTIAL_TYPES)
    elif category == 'commercial':
        projects = projects.filter(property_type__in=COMMERCIAL_TYPES)

    if phase in PHASE_STATUS_MAP:
        projects = projects.filter(status=PHASE_STATUS_MAP[phase])
    elif status:
        projects = projects.filter(status=status)

    if city:
        projects = projects.filter(city__iexact=city)
    if property_type:
        projects = projects.filter(property_type=property_type)
    if search:
        projects = projects.filter(
            Q(title__icontains=search)
            | Q(location__icontains=search)
            | Q(city__icontains=search)
            | Q(description__icontains=search)
        )

    cities = (
        Project.objects.filter(is_active=True)
        .values_list('city', flat=True)
        .distinct()
        .order_by('city')
    )

    paginator = Paginator(projects, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'cities': cities,
        'current_status': status,
        'current_category': category,
        'current_phase': phase,
        'current_city': city,
        'current_type': property_type,
        'search_query': search,
        'status_choices': Project.Status.choices,
        'property_type_choices': Project.PropertyType.choices,
        'meta_title': 'Our Projects',
        'meta_description': 'Browse residential and commercial real estate projects in Ahmedabad, Gujarat.',
    }
    return render(request, 'projects/project_list.html', context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, is_active=True)
    related_projects = (
        Project.objects.filter(is_active=True, city=project.city)
        .exclude(pk=project.pk)[:3]
    )
    inquiry_form = ProjectInquiryForm()

    context = {
        'project': project,
        'related_projects': related_projects,
        'inquiry_form': inquiry_form,
        'meta_title': project.get_meta_title(),
        'meta_description': project.get_meta_description(),
    }
    return render(request, 'projects/project_detail.html', context)


def contact(request):
    form = ContactForm()
    context = {
        'form': form,
        'meta_title': 'Contact Us',
        'meta_description': 'Get in touch with us for inquiries about our real estate projects.',
    }
    return render(request, 'projects/contact.html', context)


def about(request):
    context = {
        'meta_title': 'About Us',
        'meta_description': 'Learn about our real estate builder company and our commitment to quality.',
    }
    return render(request, 'projects/about.html', context)


@require_POST
def project_inquiry_submit(request, slug=None):
    project = None
    if slug:
        project = get_object_or_404(Project, slug=slug, is_active=True)

    form = ProjectInquiryForm(request.POST)
    if form.is_valid():
        inquiry = form.save(commit=False)
        inquiry.project = project
        inquiry.save()
        send_inquiry_notification(inquiry)

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Thank you! Your inquiry has been submitted successfully.',
            })
        messages.success(request, 'Thank you! Your inquiry has been submitted successfully.')
        if project:
            return redirect('projects:project_detail', slug=project.slug)
        return redirect('projects:home')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'errors': form.errors}, status=400)

    messages.error(request, 'Please correct the errors below.')
    if project:
        return render(request, 'projects/project_detail.html', {
            'project': project,
            'inquiry_form': form,
            'related_projects': Project.objects.filter(
                is_active=True, city=project.city
            ).exclude(pk=project.pk)[:3],
        })
    return redirect('projects:home')


@require_POST
def contact_submit(request):
    form = ContactForm(request.POST)
    if form.is_valid():
        contact_msg = form.save()
        send_contact_notification(contact_msg)

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Thank you! Your message has been sent successfully.',
            })
        messages.success(request, 'Thank you! Your message has been sent successfully.')
        return redirect('projects:contact')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'errors': form.errors}, status=400)

    messages.error(request, 'Please correct the errors below.')
    return render(request, 'projects/contact.html', {'form': form})
