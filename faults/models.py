from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class FaultCategory(models.Model):
    CATEGORY_CHOICES = [
        ('pothole', 'Pothole'),
        ('water_leak', 'Water Leak'),
        ('electricity', 'Electricity Outage'),
        ('refuse', 'Refuse Collection'),
        ('streetlight', 'Streetlight Issue'),
        ('sewer', 'Sewer Problem'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=50, choices=CATEGORY_CHOICES, unique=True)
    description = models.TextField(blank=True)
    sla_hours = models.IntegerField(default=48)
    escalation_hours = models.IntegerField(default=24)
    icon = models.CharField(max_length=50, default='fas fa-tools')  # Font Awesome icon class
    
    def get_name_display(self):
        return dict(self.CATEGORY_CHOICES).get(self.name, self.name)
    
    def __str__(self):
        return self.get_name_display()

class FaultReport(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    # Reporter Information
    reporter_name = models.CharField(max_length=100)
    reporter_email = models.EmailField()
    reporter_phone = models.CharField(max_length=15)
    
    # Fault Details
    category = models.ForeignKey(FaultCategory, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # Location
    address = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    
    # Media
    image = models.ImageField(upload_to='fault_images/', null=True, blank=True)
    
    # Tracking
    reference_number = models.CharField(max_length=20, unique=True, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    # Assignment
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_faults')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    # Admin Notes
    admin_notes = models.TextField(blank=True)
    
    def save(self, *args, **kwargs):
        if not self.reference_number:
            # Generate unique reference number: ETS-YYYYMMDD-XXXX
            import random
            import string
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = ''.join(random.choices(string.digits, k=4))
            self.reference_number = f"ETS-{date_str}-{random_str}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.reference_number} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']

class FaultUpdate(models.Model):
    fault = models.ForeignKey(FaultReport, on_delete=models.CASCADE, related_name='updates')
    status = models.CharField(max_length=20, choices=FaultReport.STATUS_CHOICES)
    comment = models.TextField()
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Update for {self.fault.reference_number} - {self.status}"
    
    class Meta:
        ordering = ['-created_at']