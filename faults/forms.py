from django import forms
from .models import FaultReport, FaultCategory

class FaultReportForm(forms.ModelForm):
    class Meta:
        model = FaultReport
        fields = [
            'reporter_name', 'reporter_email', 'reporter_phone',
            'category', 'title', 'description', 'address',
            'latitude', 'longitude', 'image'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'address': forms.TextInput(attrs={'id': 'address-input'}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})