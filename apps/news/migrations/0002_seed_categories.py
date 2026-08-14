from django.db import migrations

DEFAULT_CATEGORIES = [
    ("competicoes", "Competições", 1),
    ("cursos", "Cursos", 2),
    ("editais", "Editais", 3),
    ("selecao_estadual", "Seleção estadual", 4),
    ("institucional", "Institucional", 5),
]


def seed_categories(apps, schema_editor):
    NewsCategory = apps.get_model("news", "NewsCategory")
    for slug, name, sort_order in DEFAULT_CATEGORIES:
        NewsCategory.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "sort_order": sort_order,
                "is_active": True,
            },
        )


def unseed_categories(apps, schema_editor):
    NewsCategory = apps.get_model("news", "NewsCategory")
    slugs = [item[0] for item in DEFAULT_CATEGORIES]
    NewsCategory.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("news", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_categories, unseed_categories),
    ]
