# plots/signals.py

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.forms.models import model_to_dict
from .models import Plot, PlotHistory, ChangeLog
import json


def serialize_plot(plot):
    """Convert plot instance to JSON-serializable dict"""
    data = {}
    for field in plot._meta.fields:
        val = getattr(plot, field.name)
        if hasattr(val, 'isoformat'):
            data[field.name] = val.isoformat()
        elif hasattr(val, 'pk'):
            data[field.name] = val.pk
        else:
            data[field.name] = str(val) if val is not None else None
    return data


# Store old instance before save
@receiver(pre_save, sender=Plot)
def capture_old_plot(sender, instance, **kwargs):
    """Capture the old state before update"""
    if instance.pk:
        try:
            instance._old_instance = Plot.objects.get(pk=instance.pk)
        except Plot.DoesNotExist:
            instance._old_instance = None
    else:
        instance._old_instance = None


@receiver(post_save, sender=Plot)
def log_plot_changes(sender, instance, created, **kwargs):
    """Log changes to PlotHistory and ChangeLog after save"""

    changed_by = getattr(instance, '_changed_by', None) or instance.updated_by

    if created:
        # Log creation
        PlotHistory.objects.create(
            plot=instance,
            snapshot=serialize_plot(instance),
            changed_by=changed_by,
            change_type='CREATE',
            changed_fields=[]
        )

    else:
        old = getattr(instance, '_old_instance', None)
        if old is None:
            return

        # Find which fields changed
        changed_fields = []
        old_data = serialize_plot(old)
        new_data = serialize_plot(instance)

        skip_fields = {'updated_at', 'created_at'}

        for field_name, new_val in new_data.items():
            if field_name in skip_fields:
                continue
            old_val = old_data.get(field_name)
            if old_val != new_val:
                changed_fields.append(field_name)

                # Log each field change to ChangeLog
                ChangeLog.objects.create(
                    plot=instance,
                    field_name=field_name,
                    old_value=str(old_val) if old_val is not None else '',
                    new_value=str(new_val) if new_val is not None else '',
                    changed_by=changed_by,
                )

        if changed_fields:
            PlotHistory.objects.create(
                plot=instance,
                snapshot=new_data,
                changed_by=changed_by,
                change_type='UPDATE',
                changed_fields=changed_fields
            )
