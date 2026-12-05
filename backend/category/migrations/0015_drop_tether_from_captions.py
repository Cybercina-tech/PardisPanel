"""Other-currencies caption: Tether is gone from the banner and the dollar is added.

Captions were seeded once into the DB (apply_pardis_branding), so the code change alone
does not reach them. Only the exact old line is rewritten; edited captions are left alone.
"""

from django.db import migrations

OLD = "خرید فروش تتر | لیر | یورو | درهم"
NEW = "خرید فروش دلار | یورو | درهم | لیر"


def _rewrite(model, field, old, new):
    for obj in model._base_manager.filter(**{f"{field}__contains": old}):
        setattr(obj, field, getattr(obj, field).replace(old, new))
        obj.save(update_fields=[field])


def forwards(apps, schema_editor):
    _rewrite(apps.get_model("category", "Category"), "telegram_message_description", OLD, NEW)
    _rewrite(apps.get_model("template_editor", "Template"), "telegram_caption_template", OLD, NEW)


def backwards(apps, schema_editor):
    _rewrite(apps.get_model("category", "Category"), "telegram_message_description", NEW, OLD)
    _rewrite(apps.get_model("template_editor", "Template"), "telegram_caption_template", NEW, OLD)


class Migration(migrations.Migration):
    dependencies = [
        ("category", "0014_alter_category_managers_alter_category_account"),
        ("template_editor", "0016_alter_template_plan"),
    ]

    operations = [migrations.RunPython(forwards, backwards)]
