# plots/models.py

from django.db import models
from django.contrib.auth.models import User
import uuid

class PlotCategory(models.TextChoices):
    A = 'A', 'Category A'
    B = 'B', 'Category B'
    C = 'C', 'Category C'
    D = 'D', 'Category D'

class PossessionStatus(models.TextChoices):
    YES = 'YES', 'Yes'
    NO = 'NO', 'No'

class BuildingPlanStatus(models.TextChoices):
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'
    PENDING = 'PENDING', 'Pending'

class ConstructionStatus(models.TextChoices):
    NOT_STARTED = 'NOT_STARTED', 'Not Started'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    COMPLETED = 'COMPLETED', 'Completed'
    HALTED = 'HALTED', 'Halted'

class ViolationStatus(models.TextChoices):
    NO_VIOLATION = 'NO_VIOLATION', 'No Violation'
    MINOR = 'MINOR', 'Minor Violation'
    MAJOR = 'MAJOR', 'Major Violation'
    CRITICAL = 'CRITICAL', 'Critical Violation'

class OwningType(models.TextChoices):
    OWNER = 'OWNER', 'Owner'
    LEASEHOLD = 'LEASEHOLD', 'Leasehold'
    RENTED = 'RENTED', 'Rented'
    GOVERNMENT = 'GOVERNMENT', 'Government Allotted'
    OTHER = 'OTHER', 'Other'

class OnGroundStatus(models.TextChoices):
    VACANT = 'VACANT', 'Vacant Land'
    CONSTRUCTION = 'CONSTRUCTION', 'Under Construction'
    OPERATIONAL = 'OPERATIONAL', 'Operational'
    NON_OPERATIONAL = 'NON_OPERATIONAL', 'Non Operational'
    CLOSED = 'CLOSED', 'Closed'

class Plot(models.Model):
    # 1. Plot No (Primary Key)
    plot_no = models.CharField(max_length=50, primary_key=True, unique=True)
    
    # 2. Project Name
    project_name = models.CharField(max_length=200)
    
    # 3. Plot Category
    plot_category = models.CharField(
        max_length=1,
        choices=PlotCategory.choices,
        default=PlotCategory.A
    )
    
    # 4. Total Area
    total_area = models.DecimalField(max_digits=10, decimal_places=2, help_text="Area in sq. meters")
    
    # 4a. Excess Area/ Less Area (Calculated or Stored)
    excess_area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    less_area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    area_remarks = models.CharField(max_length=255, blank=True, null=True)
    
    # 5. Possession Status
    possession_status = models.CharField(
        max_length=3,
        choices=PossessionStatus.choices,
        default=PossessionStatus.NO
    )
    # 5a. If Yes Letter No.
    possession_letter_no = models.CharField(max_length=100, blank=True, null=True)
    possession_date = models.DateField(null=True, blank=True)
    
    # 6. Building Plan
    building_plan_status = models.CharField(
        max_length=10,
        choices=BuildingPlanStatus.choices,
        default=BuildingPlanStatus.PENDING
    )
    # 6a. Total Covered Area
    total_covered_area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # 6b. Total Open Space
    total_open_space = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # 6c. Revised Building Plan (if any)
    revised_building_plan = models.BooleanField(default=False)
    revised_plan_date = models.DateField(null=True, blank=True)
    revised_plan_details = models.TextField(blank=True, null=True)
    # 6d. Construction Status
    construction_status = models.CharField(
        max_length=15,
        choices=ConstructionStatus.choices,
        default=ConstructionStatus.NOT_STARTED
    )
    construction_start_date = models.DateField(null=True, blank=True)
    expected_completion_date = models.DateField(null=True, blank=True)
    actual_completion_date = models.DateField(null=True, blank=True)
    # 6e. Violation (if any)
    violation_status = models.CharField(
        max_length=15,
        choices=ViolationStatus.choices,
        default=ViolationStatus.NO_VIOLATION
    )
    violation_details = models.TextField(blank=True, null=True)
    violation_date = models.DateField(null=True, blank=True)
    violation_resolved = models.BooleanField(default=False)
    
    # 7. Line of Production
    line_of_production = models.CharField(max_length=200, blank=True, null=True)
    
    # 8. On Ground Status
    on_ground_status = models.CharField(
        max_length=20,
        choices=OnGroundStatus.choices,
        default=OnGroundStatus.VACANT
    )
    
    # 9. Ownership Record
    # 9a. Owner Name
    owner_name = models.CharField(max_length=200)
    # 9b. Owning Type
    owning_type = models.CharField(
        max_length=20,
        choices=OwningType.choices,
        default=OwningType.OWNER
    )
    # 9c. Owner Detail (address, contact, etc.)
    owner_address = models.TextField(blank=True, null=True)
    owner_contact = models.CharField(max_length=100, blank=True, null=True)
    owner_email = models.EmailField(blank=True, null=True)
    owner_phone = models.CharField(max_length=20, blank=True, null=True)
    # 9d. Contact Person
    contact_person_name = models.CharField(max_length=200, blank=True, null=True)
    contact_person_phone = models.CharField(max_length=20, blank=True, null=True)
    contact_person_email = models.EmailField(blank=True, null=True)
    
    # 10. Legal History (Summary)
    legal_history = models.TextField(blank=True, null=True, 
                                     help_text="Summary of legal issues if any")
    legal_status = models.CharField(max_length=100, blank=True, null=True)
    court_case_no = models.CharField(max_length=100, blank=True, null=True)
    legal_remarks = models.TextField(blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, 
                                   related_name='plots_created')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='plots_updated')
    
    class Meta:
        indexes = [
            models.Index(fields=['plot_no']),
            models.Index(fields=['project_name']),
            models.Index(fields=['plot_category']),
            models.Index(fields=['owner_name']),
            models.Index(fields=['possession_status']),
        ]
        ordering = ['plot_no']
    
    def __str__(self):
        return f"Plot {self.plot_no} - {self.project_name}"
    
    def get_total_fields_count(self):
        """Count total fields (for verification)"""
        return len([f for f in self._meta.fields if not f.auto_created])



# plots/models.py (add this after the Plot model)

class PlotHistory(models.Model):
    """
    Track all changes to Plot records
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plot = models.ForeignKey(Plot, on_delete=models.CASCADE, related_name='history')
    
    # Store the entire state as JSON
    snapshot = models.JSONField()
    
    # Change metadata
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    change_type = models.CharField(max_length=10, choices=[
        ('CREATE', 'Created'),
        ('UPDATE', 'Updated'),
        ('DELETE', 'Deleted'),
    ])
    
    # Which fields were changed
    changed_fields = models.JSONField(default=list)
    
    class Meta:
        ordering = ['-changed_at']
        verbose_name_plural = "Plot histories"
    
    def __str__(self):
        return f"History for {self.plot.plot_no} at {self.changed_at}"





# plots/models.py (add this for detailed change tracking)

class ChangeLog(models.Model):
    """
    Detailed log of individual field changes
    """
    plot = models.ForeignKey(Plot, on_delete=models.CASCADE, related_name='change_logs')
    field_name = models.CharField(max_length=100)
    old_value = models.TextField(blank=True, null=True)
    new_value = models.TextField(blank=True, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        ordering = ['-changed_at']
    
    def __str__(self):
        return f"{self.plot.plot_no} - {self.field_name} changed"    
