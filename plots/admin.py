from django.contrib import admin
from .models import Plot, PlotHistory, ChangeLog

@admin.register(Plot)
class PlotAdmin(admin.ModelAdmin):
    list_display = ['plot_no', 'project_name', 'owner_name', 'possession_status', 'on_ground_status']
    list_filter = ['plot_category', 'possession_status', 'on_ground_status', 'construction_status']
    search_fields = ['plot_no', 'project_name', 'owner_name', 'owner_phone']
    readonly_fields = ['created_at', 'updated_at', 'created_by', 'updated_by']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['plot_no', 'project_name', 'plot_category']
        }),
        ('Area Details', {
            'fields': ['total_area', 'excess_area', 'less_area', 'area_remarks']
        }),
        ('Possession Details', {
            'fields': ['possession_status', 'possession_letter_no', 'possession_date']
        }),
        ('Building & Construction', {
            'fields': ['building_plan_status', 'total_covered_area', 'total_open_space',
                      'revised_building_plan', 'revised_plan_date', 'revised_plan_details',
                      'construction_status', 'construction_start_date', 
                      'expected_completion_date', 'actual_completion_date']
        }),
        ('Violations', {
            'fields': ['violation_status', 'violation_details', 'violation_date', 'violation_resolved']
        }),
        ('Production & Status', {
            'fields': ['line_of_production', 'on_ground_status']
        }),
        ('Ownership Information', {
            'fields': ['owner_name', 'owning_type', 'owner_address', 'owner_contact',
                      'owner_email', 'owner_phone', 'contact_person_name',
                      'contact_person_phone', 'contact_person_email']
        }),
        ('Legal Information', {
            'fields': ['legal_history', 'legal_status', 'court_case_no', 'legal_remarks']
        }),
        ('Metadata', {
            'fields': ['created_at', 'updated_at', 'created_by', 'updated_by']
        }),
    ]
    
    def save_model(self, request, obj, form, change):
        if not change:  # New object
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(PlotHistory)
class PlotHistoryAdmin(admin.ModelAdmin):
    list_display = ['plot', 'changed_at', 'change_type', 'changed_by']
    list_filter = ['change_type', 'changed_at']
    readonly_fields = ['snapshot', 'changed_fields', 'changed_at', 'changed_by']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

@admin.register(ChangeLog)
class ChangeLogAdmin(admin.ModelAdmin):
    list_display = ['plot', 'field_name', 'changed_at', 'changed_by']
    list_filter = ['field_name', 'changed_at']
    readonly_fields = ['plot', 'field_name', 'old_value', 'new_value', 'changed_at', 'changed_by']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False