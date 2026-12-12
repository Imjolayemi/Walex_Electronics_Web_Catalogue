from django.urls import path
from store import views as v
urlpatterns=[path('',v.home,name='home'),path('catalogue/',v.catalogue,name='catalogue'),path('contact/',v.contact,name='contact'),path('product/<int:pk>/',v.product,name='product'),path('media/<int:pk>/',v.media,name='media'),path('admin/login/',v.signin,name='login'),path('admin/logout/',v.signout,name='logout'),path('admin/',v.dashboard,name='dashboard'),path('admin/products/',v.inventory,name='inventory'),path('admin/products/new/',v.edit,name='add'),path('admin/products/<int:pk>/',v.edit,name='edit'),path('admin/products/<int:pk>/action/',v.action,name='action'),path('admin/preview/<int:pk>/',v.preview,name='preview'),path('admin/settings/',v.store_settings,name='settings')]


urlpatterns += [
    path(
        'category-image/<int:pk>/',
        v.category_image,
        name='category_image',
    ),
]
