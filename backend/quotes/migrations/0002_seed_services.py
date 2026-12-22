from django.db import migrations

SERVICES = [
    ("Landing page", "A fast one-page website.", 150, 5),
    ("Business website", "Multi-page site with admin panel.", 400, 15),
    ("Web application", "Custom full-stack application.", 900, 30),
]


def seed(apps, schema_editor):
    Service = apps.get_model("quotes", "Service")
    for name, description, price, days in SERVICES:
        Service.objects.get_or_create(
            name=name, defaults={"description": description, "base_price": price, "base_days": days}
        )


class Migration(migrations.Migration):
    dependencies = [("quotes", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
