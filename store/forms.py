from django import forms
from .models import Product,StoreSettings,Category
class ProductForm(forms.ModelForm):
    revision=forms.IntegerField(widget=forms.HiddenInput,required=False)
    class Meta:
        model=Product
        fields=['name','sku','category','brand','model','description','specifications','warranty','price','quantity','available','status','is_demo']
        widgets={'description':forms.Textarea(attrs={'rows':4}),'specifications':forms.Textarea(attrs={'rows':4}),'warranty':forms.Textarea(attrs={'rows':2})}
class SettingsForm(forms.ModelForm):
    class Meta:
        model=StoreSettings
        fields=['about','address','hours','phone','email','whatsapp']
        widgets={k:forms.Textarea(attrs={'rows':3}) for k in ['about','address','hours']}
        
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'image']
