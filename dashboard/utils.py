from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.utils import timezone

from projects.models import Blog, Project, ProjectInquiry, Testimonial


def get_dashboard_stats():
    return {
        'total_projects': Project.objects.count(),
        'total_inquiries': ProjectInquiry.objects.count(),
        'unread_inquiries': ProjectInquiry.objects.filter(is_read=False).count(),
        'total_testimonials': Testimonial.objects.count(),
        'total_blogs': Blog.objects.count(),
        'ongoing_projects': Project.objects.filter(status=Project.Status.ONGOING).count(),
        'completed_projects': Project.objects.filter(status=Project.Status.COMPLETED).count(),
        'upcoming_projects': Project.objects.filter(status=Project.Status.UPCOMING).count(),
    }


def get_chart_data():
    six_months_ago = timezone.now() - timezone.timedelta(days=180)

    inquiry_chart = (
        ProjectInquiry.objects.filter(created_at__gte=six_months_ago)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    project_chart = (
        Project.objects.filter(created_at__gte=six_months_ago)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    status_chart = (
        Project.objects.values('status')
        .annotate(count=Count('id'))
        .order_by('status')
    )

    return {
        'inquiry_labels': [item['month'].strftime('%b %Y') for item in inquiry_chart],
        'inquiry_data': [item['count'] for item in inquiry_chart],
        'project_labels': [item['month'].strftime('%b %Y') for item in project_chart],
        'project_data': [item['count'] for item in project_chart],
        'status_labels': [dict(Project.Status.choices).get(item['status'], item['status']) for item in status_chart],
        'status_data': [item['count'] for item in status_chart],
    }


def get_recent_activities():
    activities = []

    for inquiry in ProjectInquiry.objects.select_related('project').order_by('-created_at')[:5]:
        activities.append({
            'type': 'inquiry',
            'title': f'New inquiry from {inquiry.name}',
            'subtitle': inquiry.project.title if inquiry.project else 'General',
            'time': inquiry.created_at,
            'icon': 'bi-envelope',
            'color': 'primary',
        })

    for project in Project.objects.order_by('-created_at')[:5]:
        activities.append({
            'type': 'project',
            'title': f'Project: {project.title}',
            'subtitle': project.get_status_display(),
            'time': project.created_at,
            'icon': 'bi-building',
            'color': 'success',
        })

    for blog in Blog.objects.order_by('-created_at')[:3]:
        activities.append({
            'type': 'blog',
            'title': f'Blog: {blog.title}',
            'subtitle': 'Published' if blog.is_published else 'Draft',
            'time': blog.created_at,
            'icon': 'bi-journal-text',
            'color': 'info',
        })

    activities.sort(key=lambda x: x['time'], reverse=True)
    return activities[:10]
