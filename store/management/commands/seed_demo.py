from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
from store.models import Category,Product,ProductImage
class Command(BaseCommand):
    help='Add six clearly labelled fictional demonstration products; safe to repeat.'
    def handle(self,*args,**kwargs):
        data=[('Televisions','tv','Cinematic 55-inch smart TV','TV-55',345000,'Screen: 55 inches\nResolution: 4K (demo)'),('Refrigerators','fridge','Double-door refrigerator','RF-260',425000,'Capacity: 260 litres (demo)\nFinish: Silver'),('Washing machines','washer','Front-load washing machine','WM-8',385000,'Capacity: 8 kg (demo)\nFinish: Silver'),('Air conditioners','ac','Wall-mounted air conditioner','AC-15',315000,'Capacity: 1.5 HP (demo)\nType: Split unit'),('Kitchen appliances','blender','Everyday countertop blender','BL-15',45000,'Capacity: 1.5 litres (demo)\nFinish: Black'),('Accessories','accessories','Three-socket extension board','EX-3',15000,'Sockets: 3 (demo)\nColour: White')]
        for category,asset,name,model,price,spec in data:
            c,_=Category.objects.get_or_create(name=category)
            p,new=Product.objects.get_or_create(sku='DEMO-'+model,defaults=dict(name=name,category=c,brand='Sample brand',model=model,price=price,quantity=0 if model=='EX-3' else 8,status='published',is_demo=True,specifications=spec,description='Illustrative catalogue entry. Replace with verified inventory, photographs and specifications before launch.'))
            if new:
                image=ProductImage(product=p,mime='image/png')
                image.file.save('demo-'+asset+'.png',ContentFile((settings.BASE_DIR/'static/assets'/f'{asset}.png').read_bytes()))
        self.stdout.write(self.style.SUCCESS('Demonstration products ready. No administrator account was created.'))
