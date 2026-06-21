# plots/forms.py — FULL REPLACEMENT

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import (
    Plot, PlotDocument,
    PlotCategory, PossessionStatus, BuildingPlanStatus,
    ConstructionStatus, ViolationStatus, OwningType,
    OnGroundStatus, EstateChoice, NatureChoice,
)


class PlotForm(forms.ModelForm):
    class Meta:
        model  = Plot
        fields = '__all__'
        exclude = ['created_at', 'updated_at', 'created_by', 'updated_by']
        widgets = {
            'possession_date':          forms.DateInput(attrs={'type': 'date'}),
            'revised_plan_date':        forms.DateInput(attrs={'type': 'date'}),
            'construction_start_date':  forms.DateInput(attrs={'type': 'date'}),
            'expected_completion_date': forms.DateInput(attrs={'type': 'date'}),
            'actual_completion_date':   forms.DateInput(attrs={'type': 'date'}),
            'violation_date':           forms.DateInput(attrs={'type': 'date'}),
            'owner_address':            forms.Textarea(attrs={'rows': 2}),
            'revised_plan_details':     forms.Textarea(attrs={'rows': 2}),
            'violation_details':        forms.Textarea(attrs={'rows': 2}),
            'legal_history':            forms.Textarea(attrs={'rows': 3}),
            'legal_remarks':            forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Bootstrap classes for all fields
        for name, field in self.fields.items():
            css = field.widget.attrs.get('class', '')
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = css + ' form-check-input'
            else:
                field.widget.attrs['class'] = css + ' form-control'

        # Placeholder hints
        placeholders = {
            'plot_no':             'e.g., PSIC-JHL-001',
            'project_name':        'Enter project / scheme name',
            'total_area':          'sq. meters',
            'owner_name':          'Full legal name of owner',
            'owner_cnic':          '35201-1234567-1',
            'owner_phone':         '03XX-XXXXXXX',
            'owner_email':         'email@example.com',
            'possession_letter_no':'Letter reference number',
            'court_case_no':       'e.g., CV-2022-JHL-001',
        }
        for field_name, hint in placeholders.items():
            if field_name in self.fields:
                self.fields[field_name].widget.attrs['placeholder'] = hint

        # Required fields
        for f in ['plot_no', 'project_name', 'total_area', 'owner_name', 'estate_name', 'nature']:
            if f in self.fields:
                self.fields[f].required = True

    def clean_plot_no(self):
        val = self.cleaned_data.get('plot_no', '')
        if val and len(val) < 5:
            raise forms.ValidationError("Plot number must be at least 5 characters.")
        return val

    def clean_total_area(self):
        val = self.cleaned_data.get('total_area')
        if val and val <= 0:
            raise forms.ValidationError("Total area must be greater than 0.")
        return val

    def clean_possession_letter_no(self):
        status = self.cleaned_data.get('possession_status')
        letter = self.cleaned_data.get('possession_letter_no')
        if status == 'YES' and not letter:
            raise forms.ValidationError("Required when possession status is Yes.")
        return letter

    def clean_owner_cnic(self):
        cnic = self.cleaned_data.get('owner_cnic', '')
        if cnic:
            import re
            if not re.match(r'^\d{5}-\d{7}-\d$', cnic):
                raise forms.ValidationError("CNIC format must be: 35201-1234567-1")
        return cnic


class PlotDocumentForm(forms.ModelForm):
    class Meta:
        model  = PlotDocument
        fields = ['doc_type', 'title', 'file', 'notes']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Document title'}),
            'notes': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional notes'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doc_type'].widget.attrs['class'] = 'form-control'
        self.fields['file'].widget.attrs['class']     = 'form-control'
        self.fields['file'].widget.attrs['accept']    = '.pdf'

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f:
            if not f.name.lower().endswith('.pdf'):
                raise forms.ValidationError("Only PDF files are allowed.")
            if f.size > 10 * 1024 * 1024:  # 10MB limit
                raise forms.ValidationError("File size must be under 10MB.")
        return f


# ── User forms (unchanged from before) ───────────────────────────────────────

class UserCreateForm(UserCreationForm):
    class Meta:
        model  = get_user_model()
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class UserEditForm(forms.ModelForm):
    class Meta:
        model  = get_user_model()
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
