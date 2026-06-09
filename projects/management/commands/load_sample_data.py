from datetime import date, timedelta

from django.core.management.base import BaseCommand

from projects.models import Director, HeroSlider, Project, SiteSettings, Testimonial


class Command(BaseCommand):
    help = 'Load sample data for development and demonstration'

    def handle(self, *args, **options):
        SiteSettings.objects.update_or_create(
            pk=1,
            defaults={
                'company_name': 'UNIC PROPERTY MANAGEMENT',
                'tagline': 'Building dreams into reality with premium residential and commercial projects in Ahmedabad.',
                'phone': '+91 98765 43210',
                'email': 'info@unicproperty.com',
                'address': '101, Ashram Road, Near Navrangpura, Ahmedabad, Gujarat 380009, India',
                'about_text': (
                    'UNIC Property Management is a leading real estate development company in Ahmedabad, Gujarat '
                    'with over 15 years of experience in delivering quality residential and commercial projects. '
                    'We are committed to transparency, timely delivery, and customer satisfaction across Gujarat.'
                ),
                'footer_text': 'Your trusted real estate partner in Ahmedabad, Gujarat, India.',
                'meta_title': 'UNIC Property Management - Ahmedabad Real Estate',
                'meta_description': 'Premium residential and commercial real estate projects in Ahmedabad, Gujarat, India.',
            },
        )
        self.stdout.write(self.style.SUCCESS('Site settings updated (Ahmedabad, Gujarat).'))

        directors_data = [
            {
                'name': 'Rajesh Mehta',
                'designation': 'Managing Director',
                'bio': 'Leading UNIC Property Management with 20+ years of experience in Ahmedabad\'s real estate market.',
                'order': 1,
            },
            {
                'name': 'Priya Mehta',
                'designation': 'Director — Operations',
                'bio': 'Overseeing project delivery and customer relations across all developments in Ahmedabad, Gujarat.',
                'order': 2,
            },
        ]
        for data in directors_data:
            Director.objects.update_or_create(name=data['name'], defaults=data)
        self.stdout.write(self.style.SUCCESS('Directors created.'))

        projects_data = [
            {
                'title': 'Skyline Residency',
                'short_description': 'Luxury 2 & 3 BHK apartments with panoramic city views in Ahmedabad.',
                'description': 'Skyline Residency offers premium living with world-class amenities in the heart of Ahmedabad.',
                'status': Project.Status.ONGOING,
                'property_type': Project.PropertyType.APARTMENT,
                'location': 'Satellite',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'price_display': 'Starting from ₹45 Lakhs',
                'total_units': 200,
                'area_sqft': '1200 - 1800 sq.ft.',
                'possession_date': date.today() + timedelta(days=365),
                'amenities': 'Swimming Pool, Gym, Clubhouse, 24/7 Security',
                'is_featured': True,
            },
            {
                'title': 'Green Valley Villas',
                'short_description': 'Spacious independent villas in a prime Ahmedabad location.',
                'description': 'Green Valley Villas — exclusive 4 BHK villas designed for modern families in Ahmedabad.',
                'status': Project.Status.UPCOMING,
                'property_type': Project.PropertyType.VILLA,
                'location': 'SG Highway',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'price_display': 'Starting from ₹1.2 Crore',
                'total_units': 50,
                'area_sqft': '2400 - 3200 sq.ft.',
                'possession_date': date.today() + timedelta(days=730),
                'amenities': 'Private Garden, Clubhouse, Security',
                'is_featured': True,
            },
            {
                'title': 'Metro Heights',
                'short_description': 'Premium commercial spaces on Ahmedabad\'s business corridor.',
                'description': 'Metro Heights offers state-of-the-art commercial office and retail spaces in Ahmedabad.',
                'status': Project.Status.COMPLETED,
                'property_type': Project.PropertyType.COMMERCIAL,
                'location': 'Vastrapur',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'price_display': 'Starting from ₹80 Lakhs',
                'total_units': 100,
                'area_sqft': '800 - 5000 sq.ft.',
                'possession_date': date.today() - timedelta(days=180),
                'amenities': 'Elevators, Central AC, Parking, Food Court',
                'is_featured': False,
            },
            {
                'title': 'Lakeview Apartments',
                'short_description': 'Waterfront living with stunning views in Ahmedabad.',
                'description': 'Lakeview Apartments featuring 2, 3, and 4 BHK with modern amenities in Ahmedabad.',
                'status': Project.Status.ONGOING,
                'property_type': Project.PropertyType.APARTMENT,
                'location': 'Thaltej',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'price_display': 'Starting from ₹55 Lakhs',
                'total_units': 150,
                'area_sqft': '1100 - 2200 sq.ft.',
                'possession_date': date.today() + timedelta(days=540),
                'amenities': 'Lake View, Swimming Pool, Gym, EV Charging',
                'is_featured': True,
            },
        ]

        for data in projects_data:
            project, created = Project.objects.update_or_create(
                title=data['title'],
                defaults=data,
            )
            self.stdout.write(f'  {"Created" if created else "Updated"}: {project.title}')

        testimonials_data = [
            {'name': 'Rajesh Kumar', 'designation': 'Homeowner, Ahmedabad', 'content': 'UNIC Property Management delivered exactly what they promised. Smooth and transparent process.', 'rating': 5, 'order': 1},
            {'name': 'Priya Sharma', 'designation': 'Investor, Gujarat', 'content': 'Excellent quality and on-time delivery. Highly recommended in Ahmedabad.', 'rating': 5, 'order': 2},
        ]
        for data in testimonials_data:
            Testimonial.objects.update_or_create(name=data['name'], defaults=data)

        self.stdout.write(self.style.SUCCESS('Sample data loaded successfully!'))
