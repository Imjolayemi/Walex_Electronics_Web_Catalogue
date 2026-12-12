from django.db import migrations
def seed(apps,schema_editor):
    Category=apps.get_model('store','Category')
    for name in ['Televisions','Refrigerators','Washing machines','Air conditioners','Kitchen appliances','Accessories']:Category.objects.get_or_create(name=name)
class Migration(migrations.Migration):
    dependencies=[('store','0001_initial')]
    operations=[migrations.RunPython(seed,migrations.RunPython.noop)]
