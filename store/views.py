import hashlib, io, uuid
from datetime import timedelta
from decimal import Decimal, InvalidOperation
from functools import wraps
from urllib.parse import urlencode
from PIL import Image, ImageOps, UnidentifiedImageError
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.db import transaction,IntegrityError
from django.db.models import Q, F, ProtectedError, OuterRef, Subquery
from django.http import FileResponse,Http404,HttpResponseBadRequest
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST,require_http_methods
from .models import Product,ProductImage,Category,StoreSettings,LoginLimit
from .forms import ProductForm,SettingsForm,CategoryForm

def staff(view):
    @wraps(view)
    def wrapped(request,*a,**kw):
        if not request.user.is_authenticated or not request.user.is_active or not request.user.is_staff:return redirect('login')
        return view(request,*a,**kw)
    return wrapped

def listing(request,private=False):
    rows=Product.objects.select_related('category').prefetch_related('images')
    if not private:rows=rows.filter(status='published')
    q=request.GET.get('q','').strip()
    if q:rows=rows.filter(Q(name__icontains=q)|Q(brand__icontains=q)|Q(sku__icontains=q)|Q(model__icontains=q))
    category=request.GET.get('category','')
    if category.isdigit():rows=rows.filter(category_id=category)
    if request.GET.get('brand'):rows=rows.filter(brand=request.GET['brand'])
    for key,lookup in [('min','price__gte'),('max','price__lte')]:
        try:
            value=Decimal(request.GET.get(key,''))
            if value.is_finite() and 0<=value<=9999999999:rows=rows.filter(**{lookup:value})
        except InvalidOperation:pass
    if request.GET.get('stock')=='in':rows=rows.filter(available=True,quantity__gt=0)
    if request.GET.get('stock')=='out':rows=rows.filter(Q(available=False)|Q(quantity=0))
    if private and request.GET.get('status') in dict(Product.STATUS):rows=rows.filter(status=request.GET['status'])
    order={'price_asc':'price','price_desc':'-price'}.get(request.GET.get('sort'),'-created_at')
    return Paginator(rows.order_by(order,'-pk'),12).get_page(request.GET.get('page'))

def home(request):
    category_images = ProductImage.objects.filter(
        product__category_id=OuterRef('pk'),
        product__status='published',
    ).exclude(file='').order_by(
        '-product__created_at',
        '-product_id',
        'sort_order',
        'pk',
    )

    categories = Category.objects.annotate(
        cover_image_id=Subquery(
            category_images.values('pk')[:1]
        )
    )

    featured = (
        Product.objects.filter(status='published')
        .select_related('category')
        .prefetch_related('images')[:4]
    )

    return render(request, 'home.html', {
        'categories': categories,
        'featured': featured,
    }
)

    # def home(request):return render(request,'home.html',{'featured':Product.objects.filter(status='published').select_related('category').prefetch_related('images')[:4]})

def catalogue(request):return render(request,'catalogue.html',{'page':listing(request),'brands':Product.objects.filter(status='published').order_by('brand').values_list('brand',flat=True).distinct()})
def contact(request):return render(request,'contact.html')
def product(request,pk,preview=False):
    rows=Product.objects.all() if preview else Product.objects.filter(status='published')
    p=get_object_or_404(rows,pk=pk);s=StoreSettings.objects.first()
    wa='https://wa.me/'+s.whatsapp+'?'+urlencode({'text':f'Hello Walex Electronics, I would like to enquire about {p.name} (SKU: {p.sku}). '+request.build_absolute_uri(p.get_absolute_url())}) if s and s.whatsapp else '/contact/'
    return render(request,'product.html',{'p':p,'preview':preview,'product_whatsapp':wa})
@staff
def preview(request,pk):return product(request,pk,True)
def media(request,pk):
    i=get_object_or_404(ProductImage.objects.select_related('product'),pk=pk)
    if i.product.status!='published' and not(request.user.is_authenticated and request.user.is_active and request.user.is_staff):raise Http404
    try:return FileResponse(i.file.open('rb'),content_type=i.mime)
    except FileNotFoundError:raise Http404

@require_http_methods(['GET','POST'])
def signin(request):
    error='';status=200
    if request.method=='POST':
        username=request.POST.get('username','')[:150];password=request.POST.get('password','')[:1024];now=timezone.now()
        keys=[hashlib.sha256(v.encode()).hexdigest() for v in [request.META.get('REMOTE_ADDR',''), 'user:'+username.lower()]]
        with transaction.atomic():
            blocked=False
            for key in sorted(keys):
                limit,_=LoginLimit.objects.get_or_create(key=key,defaults={'started':now})
                if limit.started<now-timedelta(minutes=15):limit.attempts=0;limit.started=now;limit.save()
                if limit.attempts>=5:blocked=True
            if not blocked:LoginLimit.objects.filter(key__in=keys).update(attempts=F('attempts')+1)
        if blocked:error='Too many attempts. Wait 15 minutes and try again.';status=429
        else:
            user=authenticate(request,username=username,password=password)
            if user and user.is_active and user.is_staff:
                login(request,user);LoginLimit.objects.filter(key__in=keys).delete();return redirect('dashboard')
            error='Username or password is incorrect.'
    return render(request,'login.html',{'error':error},status=status)
@require_POST
def signout(request):logout(request);return redirect('login')
@staff
def dashboard(request):return render(request,'dashboard.html',{'total':Product.objects.count(),'published':Product.objects.filter(status='published').count(),'drafts':Product.objects.filter(status='draft').count(),'low':Product.objects.exclude(status='archived').filter(available=True,quantity__lte=5).count(),'recent':Product.objects.order_by('-updated_at')[:6]})
@staff
def inventory(request):return render(request,'inventory.html',{'page':listing(request,True)})

def delete_files(images):
    for image in images:image.file.delete(save=False)
@staff
@require_POST
def action(request,pk):
    p=get_object_or_404(Product,pk=pk);act=request.POST.get('action')
    if act=='delete':
        with transaction.atomic():
            imgs=list(p.images.all());p.delete();transaction.on_commit(lambda:delete_files(imgs))
    elif act in dict(Product.STATUS):Product.objects.filter(pk=pk).update(status=act,revision=F('revision')+1,updated_at=timezone.now())
    else:return HttpResponseBadRequest('Invalid action')
    messages.success(request,'Product updated.');return redirect('inventory')

def prepared_images(files):
    if len(files)>8:raise ValueError('Upload a maximum of eight images.')
    results=[]
    for upload in files:
        if upload.size>5*1024*1024:raise ValueError('Each image must be 5 MB or smaller.')
        try:
            with Image.open(upload) as image:
                if image.format not in ['JPEG','PNG','WEBP'] or image.width*image.height>16000000 or max(image.size)>6000:raise ValueError('Use JPG, PNG or WebP up to 16 megapixels and 6000 pixels per side.')
                image.load();image=ImageOps.exif_transpose(image).convert('RGBA');canvas=Image.new('RGB',image.size,'white');canvas.paste(image,mask=image.getchannel('A'));out=io.BytesIO();canvas.save(out,'JPEG',quality=85);results.append(out.getvalue())
        except (UnidentifiedImageError,OSError,Image.DecompressionBombError):raise ValueError('The uploaded file is not a supported image.')
    return results
@staff

@require_http_methods(['GET','POST'])
def edit(request,pk=None):
    p=get_object_or_404(Product,pk=pk) if pk else None
    form=ProductForm(request.POST or None,instance=p,initial={'revision':p.revision if p else 0})
    if request.method=='POST' and form.is_valid():
        saved_files=[]
        try:
            uploads=prepared_images(request.FILES.getlist('photos'))
            with transaction.atomic():
                old=list(p.images.all()) if p and p.pk else []
                removes=[i for i in old if str(i.pk) in request.POST.getlist('remove_images')]
                if len(old)-len(removes)+len(uploads)>8:raise ValueError('Keep no more than eight images per product.')
                # Conditional SQL update makes revision checking atomic, including on SQLite.
                if pk:
                    changed=Product.objects.filter(pk=pk,revision=form.cleaned_data['revision']).update(revision=F('revision')+1)
                    if not changed:raise ValueError('This product changed in another window. Reload before editing again.')
                    p=form.save(commit=False);p.revision=form.cleaned_data['revision']+1;p.save()
                else:p=form.save()
                for image in old:
                    if image in removes:image.delete()
                    else:
                        try:order=int(request.POST.get('order_'+str(image.pk),image.sort_order))
                        except ValueError:raise ValueError('Image order must be a number.')
                        image.sort_order=max(0,min(order,999));image.save()
                for n,data in enumerate(uploads):
                    image=ProductImage(product=p,sort_order=100+n);image.file.save(uuid.uuid4().hex+'.jpg',ContentFile(data),save=False);saved_files.append(image);image.save()
                transaction.on_commit(lambda:delete_files(removes))
            messages.success(request,'Product saved. Only published products are visible to customers.');return redirect('edit',pk=p.pk)
        except (ValueError,IntegrityError) as exc:
            delete_files(saved_files);form.add_error(None,str(exc) if isinstance(exc,ValueError) else 'This SKU is already in use.')
    return render(request,'edit.html',{'form':form,'p':p},status=422 if request.method=='POST' else 200)
@staff
@require_http_methods(['GET','POST'])
def store_settings(request):
    obj,_=StoreSettings.objects.get_or_create(pk=1);form=SettingsForm(instance=obj);error=''

    selected_category = None
    selected_id = request.GET.get('category')

    if selected_id:
        selected_category = get_object_or_404(
            Category,
            pk=selected_id,
        )
    if request.method=='POST':
        act=request.POST.get('action')
        if act=='store':
            form=SettingsForm(request.POST,instance=obj)
            if form.is_valid():form.save();messages.success(request,'Settings saved.');return redirect('settings')
        elif act in ['category_save','category_delete']:
            cat=get_object_or_404(Category,pk=request.POST['id']) if request.POST.get('id') else None
            if act=='category_delete':
                try:
                    if cat:cat.delete()
                    return redirect('settings')
                except ProtectedError:error='Move products out of this category before deleting it.'
            else:

                cf = CategoryForm(
                    request.POST,
                    request.FILES,
                    instance=cat,
                )

                if cf.is_valid():
                    try:
                        category = cf.save(commit=False)
                        upload = cf.cleaned_data.get('image')

                        if request.FILES.get('image') and upload:
                            upload.seek(0)
                            image_data = prepared_images([upload])[0]

                            category.image = ContentFile(
                                image_data,
                                name=uuid.uuid4().hex + '.jpg',
                            )

                        category.save()
                        messages.success(request, 'Category saved.')
                        return redirect('settings')

                    except ValueError as exc:
                        error = str(exc)
                else:
                    error = ' '.join(
                        str(message)
                        for field_errors in cf.errors.values()
                        for message in field_errors
                    )

        else:error='Unknown action.'

    return render(request, 'settings.html', {
        'form': form,
        'error': error,
        'selected_category': selected_category,
    })

@require_http_methods(['GET', 'HEAD'])
def category_image(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if not category.image:
        raise Http404('No category image is available.')

    try:
        image_file = category.image.open('rb')
    except FileNotFoundError:
        raise Http404('The category image file was not found.')

    return FileResponse(
        image_file,
        content_type='image/jpeg',
    )