from django import forms
from .models import SalesData


class SalesDataFilterForm(forms.Form):
    start_date = forms.DateField(label='开始日期', required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    end_date = forms.DateField(label='结束日期', required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    product_category = forms.CharField(label='商品类别', required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入商品类别'}))
    province = forms.CharField(label='省份', required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入省份'}))
    payment_method = forms.ChoiceField(label='支付方式', required=False, choices=[('', '全部')] + list(SalesData.PAYMENT_CHOICES), widget=forms.Select(attrs={'class': 'form-select'}))
    min_amount = forms.DecimalField(label='最小金额', required=False, widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}))
    max_amount = forms.DecimalField(label='最大金额', required=False, widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}))


class SalesDataForm(forms.ModelForm):
    class Meta:
        model = SalesData
        fields = '__all__'
        widgets = {
            'order_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'payment_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'order_id': forms.TextInput(attrs={'class': 'form-control'}),
            'user_id': forms.TextInput(attrs={'class': 'form-control'}),
            'product_category': forms.TextInput(attrs={'class': 'form-control'}),
            'product_name': forms.TextInput(attrs={'class': 'form-control'}),
            'province': forms.TextInput(attrs={'class': 'form-control'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'is_returned': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class DataUploadForm(forms.Form):
    file = forms.FileField(label='选择文件', widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.xlsx,.xls,.csv'}))
