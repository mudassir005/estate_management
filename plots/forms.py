# plots/forms.py

from django import forms
from .models import Plot, PlotCategory, PossessionStatus, BuildingPlanStatus
from .models import ConstructionStatus, ViolationStatus, OwningType, OnGroundStatus
from django.contrib.admin.widgets import AdminDateWidget
import datetime

class PlotForm(forms.ModelForm):
    class Meta:
        model = Plot
        fields = '__all__'
        exclude = ['created_at', 'updated_at', 'created_by', 'updated_by']
        widgets = {
            'possession_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'revised_plan_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'construction_start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'expected_completion_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'actual_completion_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'violation_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Add Bootstrap classes to all fields
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            
            # Add placeholders for better UX
            if field_name == 'plot_no':
                field.widget.attrs['placeholder'] = 'e.g., PLT-2024-001'
            elif field_name == 'project_name':
                field.widget.attrs['placeholder'] = 'Enter project name'
            elif field_name == 'total_area':
                field.widget.attrs['placeholder'] = 'Area in sq. meters'
            elif field_name == 'possession_letter_no':
                field.widget.attrs['placeholder'] = 'Letter reference number'
            elif field_name == 'owner_name':
                field.widget.attrs['placeholder'] = 'Full name of owner'
            elif field_name == 'owner_phone':
                field.widget.attrs['placeholder'] = 'Contact number'
            elif field_name == 'owner_email':
                field.widget.attrs['placeholder'] = 'email@example.com'
            
            # Make specific fields required
            if field_name in ['plot_no', 'project_name', 'total_area', 'owner_name']:
                field.required = True
        
        # Customize choice fields with empty labels
        self.fields['plot_category'].empty_label = "Select Category"
        self.fields['possession_status'].empty_label = "Select Possession Status"
        self.fields['building_plan_status'].empty_label = "Select Building Plan Status"
        self.fields['construction_status'].empty_label = "Select Construction Status"
        self.fields['violation_status'].empty_label = "Select Violation Status"
        self.fields['owning_type'].empty_label = "Select Owning Type"
        self.fields['on_ground_status'].empty_label = "Select On Ground Status"
    
    # Custom validation examples
    def clean_plot_no(self):
        plot_no = self.cleaned_data.get('plot_no')
        if plot_no and len(plot_no) < 5:
            raise forms.ValidationError("Plot number must be at least 5 characters long")
        return plot_no
    
    def clean_total_area(self):
        total_area = self.cleaned_data.get('total_area')
        if total_area and total_area <= 0:
            raise forms.ValidationError("Total area must be greater than 0")
        return total_area
    
    def clean_possession_letter_no(self):
        possession_status = self.cleaned_data.get('possession_status')
        possession_letter_no = self.cleaned_data.get('possession_letter_no')
        
        if possession_status == 'YES' and not possession_letter_no:
            raise forms.ValidationError("Possession letter number is required when possession status is Yes")
        return possession_letter_no
