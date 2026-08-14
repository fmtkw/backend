from django.db import migrations

DEFAULT_MODALITIES = [
    ("taolu-desportivo", "Taolu Desportivo", 1),
    ("sanda", "Sanda", 2),
    ("shuai-jiao", "Shuai Jiao", 3),
    ("wushu-interno-taiji-quan", "Wushu Interno (Taiji Quan)", 4),
    ("wushu-tradicional", "Wushu Tradicional", 5),
    ("qigong-saude", "Qigong-Saúde", 6),
]


def seed_modalities(apps, schema_editor):
    Modality = apps.get_model("wushu", "Modality")
    for slug, title, sort_order in DEFAULT_MODALITIES:
        Modality.objects.get_or_create(
            slug=slug,
            defaults={
                "title": title,
                "sort_order": sort_order,
                "status": "draft",
            },
        )


def unseed_modalities(apps, schema_editor):
    Modality = apps.get_model("wushu", "Modality")
    slugs = [item[0] for item in DEFAULT_MODALITIES]
    Modality.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("wushu", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_modalities, unseed_modalities),
    ]
