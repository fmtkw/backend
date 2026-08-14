from django.db import migrations

DEFAULT_CATEGORIES = [
    ("estatuto-normativas", "Estatuto e normativas", 1),
    ("prestacao-contas", "Prestação de contas", 2),
    ("atas", "Atas", 3),
    ("relatorios-gestao", "Relatórios de gestão", 4),
    ("certidoes", "Certidões", 5),
    ("orcamento", "Orçamento", 6),
    ("custos-taxas", "Custos e taxas", 7),
    ("recursos-publicos", "Recursos públicos", 8),
    ("editais", "Editais e convocações", 9),
    ("regulamentos", "Regulamentos", 10),
    ("resultados", "Resultados", 11),
]


def seed_categories(apps, schema_editor):
    DocumentCategory = apps.get_model("documents", "DocumentCategory")
    for slug, name, sort_order in DEFAULT_CATEGORIES:
        DocumentCategory.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "sort_order": sort_order,
                "is_default": True,
                "is_active": True,
            },
        )


def unseed_categories(apps, schema_editor):
    DocumentCategory = apps.get_model("documents", "DocumentCategory")
    slugs = [item[0] for item in DEFAULT_CATEGORIES]
    DocumentCategory.objects.filter(slug__in=slugs, is_default=True).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_categories, unseed_categories),
    ]
