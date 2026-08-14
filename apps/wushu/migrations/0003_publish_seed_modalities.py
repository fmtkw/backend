from django.db import migrations

MODALITY_SUMMARIES = {
    "taolu-desportivo": "Formas atléticas com saltos, rotações e armas.",
    "sanda": "Combate desportivo com socos, chutes e quedas.",
    "shuai-jiao": "Arte de projeções e quedas tradicionais.",
    "wushu-interno-taiji-quan": "Práticas internas com foco em equilíbrio e fluidez.",
    "wushu-tradicional": "Linhas tradicionais e transmissão cultural.",
    "qigong-saude": "Exercícios de respiração, energia e bem-estar.",
}


def publish_seed_modalities(apps, schema_editor):
    Modality = apps.get_model("wushu", "Modality")
    for slug, summary in MODALITY_SUMMARIES.items():
        Modality.objects.filter(slug=slug).update(
            status="published",
            summary=summary,
            body=f"<p>{summary} Edite a ficha completa pelo painel administrativo.</p>",
        )


def unpublish_seed_modalities(apps, schema_editor):
    Modality = apps.get_model("wushu", "Modality")
    Modality.objects.filter(slug__in=MODALITY_SUMMARIES.keys()).update(status="draft")


class Migration(migrations.Migration):
    dependencies = [
        ("wushu", "0002_seed_modalities"),
    ]

    operations = [
        migrations.RunPython(publish_seed_modalities, unpublish_seed_modalities),
    ]
