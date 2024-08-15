from django.core.management.base import BaseCommand
from northwindapp.models import Report
from django.core.files.storage import default_storage

class Command(BaseCommand):
    help = 'Remove references to missing files from the database'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting cleanup...')
        count = 0
        for instance in Report.objects.all():
            if instance.report_file and not default_storage.exists(instance.report_file.name):
                instance.report_file = None
                instance.save()
                count += 1
        self.stdout.write(f'Cleanup complete. {count} records updated.')