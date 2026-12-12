from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    image = models.ImageField(
        upload_to='categories/',
        blank=True,
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class Product(models.Model):
    STATUS=[('draft','Draft — private'),('published','Published — visible'),('archived','Archived — private')]
    name=models.CharField(max_length=160)
    sku=models.CharField(max_length=60,unique=True)
    category=models.ForeignKey(Category,on_delete=models.PROTECT)
    brand=models.CharField(max_length=80)
    model=models.CharField(max_length=100)
    description=models.TextField(blank=True,max_length=10000)
    specifications=models.TextField(blank=True,max_length=10000,help_text='One per line: Capacity: 8 kg')
    warranty=models.TextField(blank=True,max_length=3000)
    price=models.DecimalField(max_digits=12,decimal_places=2,validators=[MinValueValidator(0)])
    quantity=models.PositiveIntegerField(default=0,validators=[MaxValueValidator(1000000)])
    available=models.BooleanField(default=True)
    status=models.CharField(max_length=12,choices=STATUS,default='draft')
    is_demo=models.BooleanField(default=False)
    revision=models.PositiveIntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta: ordering=['-created_at','-pk']
    @property
    def in_stock(self): return self.available and self.quantity>0
    @property
    def image_url(self):
        image=self.images.first()
        return reverse('media',args=[image.pk]) if image else '/static/assets/placeholder.svg'
    @property
    def specs(self): return [line.partition(':')[::2] for line in self.specifications.splitlines() if line.strip()]
    def get_absolute_url(self): return reverse('product',args=[self.pk])
class ProductImage(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='images')
    file=models.FileField(upload_to='products/')
    mime=models.CharField(max_length=30,default='image/jpeg')
    sort_order=models.PositiveIntegerField(default=0)
    class Meta: ordering=['sort_order','pk']
class StoreSettings(models.Model):
    about=models.TextField(blank=True,max_length=3000)
    address=models.TextField(blank=True,max_length=500)
    hours=models.TextField(blank=True,max_length=500)
    phone=models.CharField(blank=True,max_length=100)
    email=models.EmailField(blank=True)
    whatsapp=models.CharField(blank=True,max_length=15,validators=[RegexValidator(r'^[1-9][0-9]{7,14}$','Use international digits only, e.g. 234 followed by your number without the leading zero.')])
class LoginLimit(models.Model):
    key=models.CharField(max_length=64,unique=True)
    attempts=models.PositiveIntegerField(default=0)
    started=models.DateTimeField()
