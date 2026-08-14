from django.db import migrations

PAGE_CONTENT = {
    "federacao": {
        "summary": "História, missão e vínculo com a CBKW.",
        "body": "<p>Conteúdo institucional da Federação Matogrossense de Kung Fu / Wushu. Edite este texto pelo painel administrativo ou Django admin.</p>",
    },
    "organizacao": {
        "summary": "Diretoria, conselhos e mandatos.",
        "body": "<p>Informações sobre a organização da federação. Os membros da diretoria são exibidos na página Organização.</p>",
    },
    "wushu": {
        "summary": "O que é Wushu, histórico e vínculo olímpico.",
        "body": "<p>Wushu é a denominação oficial das artes marciais chinesas no esporte. Este texto pode ser enriquecido com imagens e links.</p>",
    },
    "contato": {
        "summary": "Endereço, canais e horário de atendimento.",
        "body": "<p><strong>Sede:</strong> Cuiabá — MT<br><strong>E-mail:</strong> secretaria@fkfmt.org.br<br><strong>Telefone:</strong> (65) 0000-0000</p><p>Formulário de contato e mapa entram em uma próxima entrega (RF-05).</p>",
    },
}


def publish_seed_pages(apps, schema_editor):
    Page = apps.get_model("cms", "Page")
    for slug, content in PAGE_CONTENT.items():
        Page.objects.filter(slug=slug).update(
            status="published",
            summary=content["summary"],
            body=content["body"],
        )


def unpublish_seed_pages(apps, schema_editor):
    Page = apps.get_model("cms", "Page")
    Page.objects.filter(slug__in=PAGE_CONTENT.keys()).update(status="draft")


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0002_seed_pages"),
    ]

    operations = [
        migrations.RunPython(publish_seed_pages, unpublish_seed_pages),
    ]
