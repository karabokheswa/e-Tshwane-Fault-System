from django.core.management.base import BaseCommand
from faults.models import FaultCategory

class Command(BaseCommand):
    help = 'Populate fault categories'
    
    def handle(self, *args, **options):
        categories = [
            ('pothole', 'Pothole', 'Report potholes on roads'),
            ('water_leak', 'Water Leak', 'Report water leaks and burst pipes'),
            ('electricity', 'Electricity Outage', 'Report power outages and electrical faults'),
            ('refuse', 'Refuse Collection', 'Report missed refuse collection'),
            ('streetlight', 'Streetlight Issue', 'Report faulty streetlights'),
            ('sewer', 'Sewer Problem', 'Report sewer blockages and overflows'),
            ('other', 'Other', 'Other municipal faults'),
        ]
        
        for cat in categories:
            FaultCategory.objects.get_or_create(
                name=cat[0],
                defaults={'description': cat[2]}
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully populated categories'))