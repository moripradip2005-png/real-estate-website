from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class SiteSettings(models.Model):
    """Singleton model for global site configuration."""

    company_name = models.CharField(max_length=200, default='UNIC PROPERTY MANAGEMENT')
    tagline = models.CharField(max_length=300, blank=True)
    logo = models.ImageField(upload_to='site/', blank=True, null=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    google_maps_api_key = models.CharField(max_length=200, blank=True)
    google_maps_embed_url = models.URLField(blank=True, help_text='Google Maps embed iframe URL')
    facebook_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    about_text = models.TextField(blank=True)
    footer_text = models.TextField(blank=True)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    sitemap_enabled = models.BooleanField(default=True)
    robots_txt_content = models.TextField(
        blank=True,
        help_text='Custom robots.txt content. Leave blank for default.',
    )

    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    def __str__(self):
        return self.company_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Director(models.Model):
    """Property owners / directors displayed on the website."""

    name = models.CharField(max_length=120)
    designation = models.CharField(max_length=120, default='Director')
    bio = models.TextField(blank=True)
    image = models.ImageField(upload_to='directors/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        verbose_name = 'Director / Owner'
        verbose_name_plural = 'Directors / Owners'

    def __str__(self):
        return f'{self.name} — {self.designation}'


class HeroSlider(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=400, blank=True)
    image = models.ImageField(upload_to='hero/')
    button_text = models.CharField(max_length=100, default='Explore Projects')
    button_link = models.CharField(max_length=300, default='/projects/')
    secondary_button_text = models.CharField(max_length=100, blank=True, default='Contact Us')
    secondary_button_link = models.CharField(max_length=300, blank=True, default='/contact/')
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', '-created_at']
        verbose_name = 'Hero Slider'
        verbose_name_plural = 'Hero Sliders'

    def __str__(self):
        return self.title


class Project(models.Model):
    class Status(models.TextChoices):
        ONGOING = 'ongoing', 'Ongoing'
        COMPLETED = 'completed', 'Completed'
        UPCOMING = 'upcoming', 'Upcoming'

    class PropertyType(models.TextChoices):
        APARTMENT = 'apartment', 'Apartment'
        VILLA = 'villa', 'Villa'
        PLOT = 'plot', 'Plot'
        COMMERCIAL = 'commercial', 'Commercial'
        MIXED = 'mixed', 'Mixed Use'

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    short_description = models.CharField(max_length=300)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ONGOING)
    property_type = models.CharField(
        max_length=20, choices=PropertyType.choices, default=PropertyType.APARTMENT
    )
    location = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    price_from = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_to = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_display = models.CharField(
        max_length=100, blank=True, help_text='e.g. "Starting from ₹45 Lakhs"'
    )
    total_units = models.PositiveIntegerField(default=0)
    area_sqft = models.CharField(max_length=100, blank=True, help_text='e.g. 1200 - 2400 sq.ft.')
    possession_date = models.DateField(null=True, blank=True)
    featured_image = models.ImageField(upload_to='projects/featured/', blank=True, null=True)
    brochure = models.FileField(upload_to='projects/brochures/', blank=True, null=True)
    amenities = models.TextField(
        blank=True, help_text='Comma-separated list of amenities'
    )
    map_url = models.URLField(blank=True, help_text='Google Maps embed or location URL')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    floor_plan = models.FileField(upload_to='projects/floorplans/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'is_active']),
            models.Index(fields=['city']),
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('projects:project_detail', kwargs={'slug': self.slug})

    def get_amenities_list(self):
        if not self.amenities:
            return []
        return [a.strip() for a in self.amenities.split(',') if a.strip()]

    def get_meta_title(self):
        return self.meta_title or f'{self.title} | Real Estate Project'

    def get_meta_description(self):
        return self.meta_description or self.short_description

    @property
    def status_badge_class(self):
        return {
            'ongoing': 'bg-warning text-dark',
            'completed': 'bg-success',
            'upcoming': 'bg-info text-dark',
        }.get(self.status, 'bg-secondary')


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='projects/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.project.title} - Image {self.order}'


class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    designation = models.CharField(max_length=100, blank=True)
    company = models.CharField(max_length=100, blank=True)
    content = models.TextField()
    image = models.ImageField(upload_to='testimonials/', blank=True, null=True)
    rating = models.PositiveSmallIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.name


class ProjectInquiry(models.Model):
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name='inquiries', null=True, blank=True
    )
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    message = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Project Inquiries'

    def __str__(self):
        project_name = self.project.title if self.project else 'General'
        return f'{self.name} - {project_name}'


class Blog(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    image = models.ImageField(upload_to='blogs/', blank=True, null=True)
    excerpt = models.CharField(max_length=300, blank=True)
    content = models.TextField()
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Blog.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('projects:blog_detail', kwargs={'slug': self.slug})


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.subject}'
