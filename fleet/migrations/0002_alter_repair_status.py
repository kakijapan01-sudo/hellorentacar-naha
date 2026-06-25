from django.db import migrations, models


def finished_to_done(apps, schema_editor):
    repair = apps.get_model("fleet", "Repair")
    repair.objects.filter(status="finished").update(status="done")


class Migration(migrations.Migration):
    dependencies = [
        ("fleet", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(finished_to_done, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="repair",
            name="status",
            field=models.CharField(
                choices=[
                    ("planned", "Planned"),
                    ("in_progress", "In progress"),
                    ("done", "Done"),
                    ("cancelled", "Cancelled"),
                ],
                default="planned",
                max_length=20,
            ),
        ),
    ]
