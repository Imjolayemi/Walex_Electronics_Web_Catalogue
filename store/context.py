from .models import Category,StoreSettings
from urllib.parse import urlencode
def common(request):
    settings=StoreSettings.objects.first()
    whatsapp='https://wa.me/'+settings.whatsapp+'?'+urlencode({'text':'Hello Walex Electronics, I would like to enquire about your products.'}) if settings and settings.whatsapp else '/contact/'
    return {'categories':Category.objects.all(),'store':settings,'whatsapp':whatsapp,'is_admin':request.path.startswith('/admin/') and not request.path.startswith('/admin/login'),'title':'Walex Electronics'}
