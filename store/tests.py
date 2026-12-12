import io,tempfile,shutil
from decimal import Decimal
from urllib.parse import urlparse,parse_qs
from PIL import Image
from django.test import TestCase,Client,override_settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from .models import Product,ProductImage,Category,StoreSettings
from .views import prepared_images
class CatalogueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin=get_user_model().objects.create_superuser('owner','owner@example.test','test-password-long-23')
        cls.customer=get_user_model().objects.create_user('customer',password='test-password-long-23')
        cls.cat=Category.objects.first()
    def setUp(self):
        self.dir=tempfile.mkdtemp();self.settings_override=override_settings(MEDIA_ROOT=self.dir);self.settings_override.enable()
        self.client.force_login(self.admin)
        self.data=dict(name='Test refrigerator',sku='QA-01',category=self.cat.pk,brand='Example',model='R1',description='<script>alert(1)</script>',specifications='Capacity: 100 L',warranty='',price='12500.50',quantity=3,available='on',status='draft',revision=0)
    def tearDown(self):self.settings_override.disable();shutil.rmtree(self.dir,ignore_errors=True)
    def photo(self):
        b=io.BytesIO();Image.new('RGB',(40,30),'orange').save(b,'PNG');return SimpleUploadedFile('photo.png',b.getvalue(),content_type='image/png')
    def create(self,status='draft',photo=False):
        data={**self.data,'status':status}
        if photo:data['photos']=self.photo()
        r=self.client.post('/admin/products/new/',data);self.assertEqual(r.status_code,302)
        return Product.objects.get(sku='QA-01')
    def test_nine_page_types_render(self):
        p=self.create('published')
        for path in ['/','/catalogue/','/contact/',p.get_absolute_url(),'/admin/login/','/admin/','/admin/products/',f'/admin/products/{p.pk}/','/admin/settings/']:
            with self.subTest(path=path):self.assertEqual(self.client.get(path).status_code,200)
    def test_anonymous_and_nonstaff_blocked(self):
        for c in [Client(),self.client]:
            if c==self.client:c.force_login(self.customer)
            for path in ['/admin/','/admin/products/','/admin/products/new/','/admin/settings/','/admin/preview/1/']:
                self.assertRedirects(c.get(path),'/admin/login/',fetch_redirect_response=False)
    def test_csrf_enforced(self):
        c=Client(enforce_csrf_checks=True);self.assertEqual(c.post('/admin/login/',{}).status_code,403)
        c.force_login(self.admin);self.assertEqual(c.post('/admin/products/new/',self.data).status_code,403)
    def test_draft_product_and_image_private(self):
        p=self.create(photo=True);i=p.images.first();anon=Client()
        self.assertEqual(anon.get(p.get_absolute_url()).status_code,404);self.assertEqual(anon.get(f'/media/{i.pk}/').status_code,404)
        self.assertNotContains(anon.get('/catalogue/'),'Test refrigerator');self.assertEqual(self.client.get(f'/admin/preview/{p.pk}/').status_code,200)
    def test_publication_and_archival(self):
        p=self.create(photo=True);i=p.images.first()
        for status,code in [('published',200),('draft',404),('archived',404)]:
            self.client.post(f'/admin/products/{p.pk}/action/',{'action':status})
            self.assertEqual(Client().get(p.get_absolute_url()).status_code,code);self.assertEqual(Client().get(f'/media/{i.pk}/').status_code,code)
    def test_upload_reencoded(self):
        p=self.create(photo=True);i=p.images.first();self.assertTrue(i.file.name.endswith('.jpg'))
        with i.file.open() as f:self.assertEqual(Image.open(f).format,'JPEG')
    def test_svg_upload_rejected(self):
        r=self.client.post('/admin/products/new/',{**self.data,'photos':SimpleUploadedFile('bad.svg',b'<svg/>')});self.assertEqual(r.status_code,422);self.assertEqual(Product.objects.count(),0)
    def test_oversized_upload_rejected(self):
        with self.assertRaises(ValueError):prepared_images([SimpleUploadedFile('big.png',b'x'*(5*1024*1024+1))])
    def test_negative_price_and_duplicate_sku(self):
        self.assertEqual(self.client.post('/admin/products/new/',{**self.data,'price':'-1'}).status_code,422)
        self.create();self.assertEqual(self.client.post('/admin/products/new/',self.data).status_code,422)
    def test_stale_revision_rejected(self):
        p=self.create();path=f'/admin/products/{p.pk}/';data={**self.data,'revision':p.revision}
        self.assertEqual(self.client.post(path,data).status_code,302)
        self.assertEqual(self.client.post(path,{**data,'name':'Stale'}).status_code,422);p.refresh_from_db();self.assertNotEqual(p.name,'Stale')
    def test_images_order_and_remove(self):
        p=self.create(photo=True);first=p.images.first();path=f'/admin/products/{p.pk}/'
        self.client.post(path,{**self.data,'revision':p.revision,'photos':self.photo()});p.refresh_from_db();second=p.images.last()
        self.client.post(path,{**self.data,'revision':p.revision,'order_'+str(first.pk):20,'order_'+str(second.pk):0});p.refresh_from_db();self.assertEqual(p.images.first().pk,second.pk)
        with self.captureOnCommitCallbacks(execute=True):self.client.post(path,{**self.data,'revision':p.revision,'remove_images':[second.pk]})
        self.assertFalse(second.file.storage.exists(second.file.name));self.assertEqual(p.images.count(),1)
    def test_delete_removes_images(self):
        p=self.create(photo=True);i=p.images.first()
        with self.captureOnCommitCallbacks(execute=True):self.client.post(f'/admin/products/{p.pk}/action/',{'action':'delete'})
        self.assertFalse(Product.objects.filter(pk=p.pk).exists());self.assertFalse(i.file.storage.exists(i.file.name))
    def test_escaped_description_and_money(self):
        p=self.create('published');r=Client().get(p.get_absolute_url());self.assertContains(r,'&lt;script&gt;');self.assertNotContains(r,'<script>alert');self.assertContains(r,'₦12,500.50')
    def test_search_filters(self):
        p=self.create('published')
        for params,count in [({'q':'refrigerator'},1),({'brand':'Wrong'},0),({'min':'13000'},0),({'max':'12000'},0),({'category':self.cat.pk,'stock':'in'},1),({'stock':'out'},0),({'min':'NaN'},1)]:
            r=Client().get('/catalogue/',params);self.assertEqual(r.context['page'].paginator.count,count)
    def test_pagination_sort(self):
        for n in range(13):Product.objects.create(name='Item '+str(n),sku=str(n),category=self.cat,brand='B',model='M',price=n,quantity=1,status='published')
        r=Client().get('/catalogue/',{'sort':'price_asc'});self.assertEqual(len(r.context['page']),12);self.assertEqual(r.context['page'][0].price,0)
        r=Client().get('/catalogue/',{'sort':'price_desc','page':2});self.assertEqual(len(r.context['page']),1);self.assertEqual(r.context['page'][0].price,0)
    def test_whatsapp_encoding(self):
        StoreSettings.objects.create(pk=1,whatsapp='2348000000000');p=self.create('published');r=Client().get(p.get_absolute_url());wa=r.context['product_whatsapp'];msg=parse_qs(urlparse(wa).query)['text'][0];self.assertIn(p.name,msg);self.assertIn(p.sku,msg);self.assertIn(p.get_absolute_url(),msg)
    def test_store_and_categories(self):
        self.client.post('/admin/settings/',{'action':'category_save','name':'New category'});c=Category.objects.get(name='New category')
        self.client.post('/admin/settings/',{'action':'category_save','id':c.pk,'name':'Renamed'});c.refresh_from_db();self.assertEqual(c.name,'Renamed')
        self.client.post('/admin/settings/',{'action':'category_delete','id':c.pk});self.assertFalse(Category.objects.filter(pk=c.pk).exists())
        p=self.create();r=self.client.post('/admin/settings/',{'action':'category_delete','id':p.category_id});self.assertContains(r,'Move products out')
    def test_login_logout_rate_limit(self):
        c=Client();self.assertRedirects(c.post('/admin/login/',{'username':'owner','password':'test-password-long-23'}),'/admin/',fetch_redirect_response=False)
        self.assertEqual(c.get('/admin/logout/').status_code,405);c.post('/admin/logout/');self.assertEqual(c.get('/admin/').status_code,302)
        for _ in range(5):self.assertEqual(c.post('/admin/login/',{'username':'owner','password':'wrong'}).status_code,200)
        self.assertEqual(c.post('/admin/login/',{'username':'owner','password':'wrong'}).status_code,429)
    def test_no_default_admin_and_idempotent_demo(self):
        before=get_user_model().objects.count();call_command('seed_demo',verbosity=0);call_command('seed_demo',verbosity=0);self.assertEqual(Product.objects.filter(is_demo=True).count(),6);self.assertEqual(get_user_model().objects.count(),before)
    def test_zero_stock(self):
        p=self.create('published');p.quantity=0;p.save();self.assertContains(Client().get(p.get_absolute_url()),'Out of stock')
    def test_private_configuration_not_served(self):
        for path in ['/.local-secret','/db.sqlite3','/config/settings.py','/media/products/photo.jpg']:self.assertEqual(Client().get(path).status_code,404)
