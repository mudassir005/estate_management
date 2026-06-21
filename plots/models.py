# plots/models.py

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid


# ─────────────────────────────────────────
# CUSTOM USER & ROLES
# ─────────────────────────────────────────

class UserRole(models.TextChoices):
    ADMIN      = 'ADMIN',      'Admin'
    DATA_ENTRY = 'DATA_ENTRY', 'Data Entry'
    VIEWER     = 'VIEWER',     'Viewer'


class CustomUser(AbstractUser):
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.VIEWER,
    )

    def is_admin(self):
        return self.role == UserRole.ADMIN

    def is_data_entry(self):
        return self.role == UserRole.DATA_ENTRY

    def is_viewer(self):
        return self.role == UserRole.VIEWER

    def can_edit(self):
        return self.role in [UserRole.ADMIN, UserRole.DATA_ENTRY]

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


# ─────────────────────────────────────────
# CHOICE CLASSES
# ─────────────────────────────────────────

class PlotCategory(models.TextChoices):
    A = 'A', 'Category A'
    B = 'B', 'Category B'
    C = 'C', 'Category C'
    D = 'D', 'Category D'

class PossessionStatus(models.TextChoices):
    YES = 'YES', 'Yes'
    NO  = 'NO',  'No'

class BuildingPlanStatus(models.TextChoices):
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'
    PENDING  = 'PENDING',  'Pending'

class ConstructionStatus(models.TextChoices):
    NOT_STARTED = 'NOT_STARTED', 'Not Started'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    COMPLETED   = 'COMPLETED',   'Completed'
    HALTED      = 'HALTED',      'Halted'

class ViolationStatus(models.TextChoices):
    NO_VIOLATION = 'NO_VIOLATION', 'No Violation'
    MINOR        = 'MINOR',        'Minor Violation'
    MAJOR        = 'MAJOR',        'Major Violation'
    CRITICAL     = 'CRITICAL',     'Critical Violation'

class OwningType(models.TextChoices):
    OWNER      = 'OWNER',      'Owner'
    LEASEHOLD  = 'LEASEHOLD',  'Leasehold'
    RENTED     = 'RENTED',     'Rented'
    GOVERNMENT = 'GOVERNMENT', 'Government Allotted'
    OTHER      = 'OTHER',      'Other'

class OnGroundStatus(models.TextChoices):
    VACANT          = 'VACANT',          'Vacant Land'
    CONSTRUCTION    = 'CONSTRUCTION',    'Under Construction'
    OPERATIONAL     = 'OPERATIONAL',     'Operational'
    NON_OPERATIONAL = 'NON_OPERATIONAL', 'Non Operational'
    CLOSED          = 'CLOSED',          'Closed'

class EstateChoice(models.TextChoices):
    JHELUM     = 'JHELUM',     'Jhelum SIE'
    TAXILA     = 'TAXILA',     'Taxila SIE'
    GUJAR_KHAN = 'GUJAR_KHAN', 'Gujar Khan SIE'
    CHAKWAL    = 'CHAKWAL',    'Chakwal SIE'

class NatureChoice(models.TextChoices):
    INDUSTRIAL = 'INDUSTRIAL', 'Industrial'
    COMMERCIAL = 'COMMERCIAL', 'Commercial'


# ─────────────────────────────────────────
# PLOT MODEL
# ─────────────────────────────────────────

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

    # 4. Estate & Nature
    estate_name = models.CharField(
        max_length=20,
        choices=EstateChoice.choices,
        default=EstateChoice.JHELUM
    )
    nature = models.CharField(
        max_length=15,
        choices=NatureChoice.choices,
        default=NatureChoice.INDUSTRIAL
    )

    # 5. Total Area
    total_area   = models.DecimalField(max_digits=10, decimal_places=2, help_text="Area in sq. meters")
    excess_area  = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    less_area    = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    area_remarks = models.CharField(max_length=255, blank=True, null=True)

    # 6. Possession Status
    possession_status    = models.CharField(max_length=3,   choices=PossessionStatus.choices,  default=PossessionStatus.NO)
    possession_letter_no = models.CharField(max_length=100, blank=True, null=True)
    possession_date      = models.DateField(null=True, blank=True)

    # 7. Building Plan
    building_plan_status  = models.CharField(max_length=10, choices=BuildingPlanStatus.choices, default=BuildingPlanStatus.PENDING)
    total_covered_area    = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_open_space      = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    revised_building_plan = models.BooleanField(default=False)
    revised_plan_date     = models.DateField(null=True, blank=True)
    revised_plan_details  = models.TextField(blank=True, null=True)

    # 8. Construction Status
    construction_status      = models.CharField(max_length=15, choices=ConstructionStatus.choices, default=ConstructionStatus.NOT_STARTED)
    construction_start_date  = models.DateField(null=True, blank=True)
    expected_completion_date = models.DateField(null=True, blank=True)
    actual_completion_date   = models.DateField(null=True, blank=True)

    # 9. Violation
    violation_status   = models.CharField(max_length=15, choices=ViolationStatus.choices, default=ViolationStatus.NO_VIOLATION)
    violation_details  = models.TextField(blank=True, null=True)
    violation_date     = models.DateField(null=True, blank=True)
    violation_resolved = models.BooleanField(default=False)

    # 10. Line of Production
    line_of_production = models.CharField(max_length=200, blank=True, null=True)

    # 11. On Ground Status
    on_ground_status = models.CharField(max_length=20, choices=OnGroundStatus.choices, default=OnGroundStatus.VACANT)

    # 12. Ownership Record
    owner_name    = models.CharField(max_length=200)
    owner_cnic    = models.CharField(max_length=15, blank=True, null=True, help_text="Format: 35201-1234567-1")
    owning_type   = models.CharField(max_length=20, choices=OwningType.choices, default=OwningType.OWNER)
    owner_address = models.TextField(blank=True, null=True)
    owner_contact = models.CharField(max_length=100, blank=True, null=True)
    owner_email   = models.EmailField(blank=True, null=True)
    owner_phone   = models.CharField(max_length=20, blank=True, null=True)

    # 12a. Contact Person
    contact_person_name  = models.CharField(max_length=200, blank=True, null=True)
    contact_person_phone = models.CharField(max_length=20,  blank=True, null=True)
    contact_person_email = models.EmailField(blank=True, null=True)

    # 13. Legal History
    legal_history = models.TextField(blank=True, null=True, help_text="Summary of legal issues if any")
    legal_status  = models.CharField(max_length=100, blank=True, null=True)
    court_case_no = models.CharField(max_length=100, blank=True, null=True)
    legal_remarks = models.TextField(blank=True, null=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='plots_created'
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='plots_updated'
    )

    class Meta:
        indexes = [
            models.Index(fields=['plot_no']),
            models.Index(fields=['project_name']),
            models.Index(fields=['plot_category']),
            models.Index(fields=['owner_name']),
            models.Index(fields=['possession_status']),
            models.Index(fields=['estate_name']),
        ]
        ordering = ['plot_no']

    def __str__(self):
        return f"Plot {self.plot_no} - {self.project_name}"

    def get_total_fields_count(self):
        return len([f for f in self._meta.fields if not f.auto_created])


# ─────────────────────────────────────────
# PLOT HISTORY
# ─────────────────────────────────────────

class PlotHistory(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plot        = models.ForeignKey(Plot, on_delete=models.CASCADE, related_name='history')
    snapshot    = models.JSONField()
    changed_at  = models.DateTimeField(auto_now_add=True)
    changed_by  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    change_type = models.CharField(max_length=10, choices=[
        ('CREATE', 'Created'),
        ('UPDATE', 'Updated'),
        ('DELETE', 'Deleted'),
    ])
    changed_fields = models.JSONField(default=list)

    class Meta:
        ordering = ['-changed_at']
        verbose_name_plural = "Plot histories"

    def __str__(self):
        return f"History for {self.plot.plot_no} at {self.changed_at}"


# ─────────────────────────────────────────
# CHANGE LOG
# ─────────────────────────────────────────

class ChangeLog(models.Model):
    plot       = models.ForeignKey(Plot, on_delete=models.CASCADE, related_name='change_logs')
    field_name = models.CharField(max_length=100)
    old_value  = models.TextField(blank=True, null=True)
    new_value  = models.TextField(blank=True, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        ordering = ['-changed_at']

    def __str__(self):
        return f"{self.plot.plot_no} - {self.field_name} changed"


# ─────────────────────────────────────────
# PLOT DOCUMENTS
# ─────────────────────────────────────────

class PlotDocument(models.Model):
    """PDF documents attached to a plot."""

    DOC_TYPE_CHOICES = [
        ('POSSESSION_LETTER', 'Possession Letter'),
        ('BUILDING_PLAN',     'Building Plan'),
        ('LEGAL_DOCUMENT',    'Legal Document'),
        ('OWNERSHIP_DEED',    'Ownership Deed'),
        ('NOC',               'NOC / Clearance'),
        ('OTHER',             'Other'),
    ]

    plot        = models.ForeignKey(Plot, on_delete=models.CASCADE, related_name='documents')
    doc_type    = models.CharField(max_length=20, choices=DOC_TYPE_CHOICES, default='OTHER')
    title       = models.CharField(max_length=200)
    file        = models.FileField(upload_to='plot_documents/%Y/%m/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    notes       = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.plot.plot_no} — {self.title}"

    def filename(self):
        import os
        return os.path.basename(self.file.name)
