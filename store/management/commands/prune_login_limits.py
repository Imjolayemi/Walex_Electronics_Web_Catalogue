from datetime import timedelta
from django.utils import timezone
from django.core.management.base import BaseCommand
from store.models import LoginLimit
class Command(BaseCommand):
    help='Remove rate-limit entries older than one day.'
    def handle(self,*args,**kwargs):
        n,_=LoginLimit.objects.filter(started__lt=timezone.now()-timedelta(days=1)).delete()
        self.stdout.write(f'Removed {n} expired entries.')
