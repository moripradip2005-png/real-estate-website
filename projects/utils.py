from django.conf import settings
from django.core.mail import send_mail


def send_inquiry_notification(inquiry):
    """Send email notification for project inquiry."""
    project_name = inquiry.project.title if inquiry.project else 'General Inquiry'
    subject = f'New Project Inquiry: {project_name}'
    message = (
        f'New inquiry received:\n\n'
        f'Name: {inquiry.name}\n'
        f'Email: {inquiry.email}\n'
        f'Phone: {inquiry.phone}\n'
        f'Project: {project_name}\n'
        f'Message: {inquiry.message or "N/A"}\n'
    )
    recipient = getattr(settings, 'ADMIN_NOTIFICATION_EMAIL', settings.DEFAULT_FROM_EMAIL)
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=True,
    )


def send_contact_notification(contact):
    """Send email notification for contact form submission."""
    subject = f'New Contact Message: {contact.subject}'
    message = (
        f'New contact message received:\n\n'
        f'Name: {contact.name}\n'
        f'Email: {contact.email}\n'
        f'Phone: {contact.phone or "N/A"}\n'
        f'Subject: {contact.subject}\n'
        f'Message: {contact.message}\n'
    )
    recipient = getattr(settings, 'ADMIN_NOTIFICATION_EMAIL', settings.DEFAULT_FROM_EMAIL)
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=True,
    )
