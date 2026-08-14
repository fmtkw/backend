from django.db import migrations

DEFAULT_PAGES = [
    ("federacao", "Federação"),
    ("organizacao", "Organização"),
    ("wushu", "Wushu"),
    ("contato", "Contato"),
]


def seed_pages(apps, schema_editor):
    Page = apps.get_model("cms", "Page")
    for slug, title in DEFAULT_PAGES:
        Page.objects.get_or_create(
            slug=slug,
            defaults={
                "title": title,
                "summary": "",
                "body": "",
                "status": "draft",
            },
        )


def unseed_pages(apps, schema_editor):
    Page = apps.get_model("cms", "Page")
    slugs = [item[0] for item in DEFAULT_PAGES]
    Page.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_pages, unseed_pages),
    ]
