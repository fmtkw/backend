from __future__ import annotations

from typing import Any

from django.db import transaction

from apps.audit.services import record_audit
from apps.cms.models import BoardMember, FaqItem, FaqTheme, Page
from apps.core.publishing import PublicationStatus, build_unique_slug, sanitize_rich_html


def get_client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


@transaction.atomic
def create_page(
    *,
    title: str,
    summary: str = "",
    body: str = "",
    status: str = PublicationStatus.DRAFT,
    published_at=None,
    og_title: str = "",
    og_description: str = "",
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> Page:
    page = Page.objects.create(
        title=title.strip(),
        summary=summary.strip(),
        body=sanitize_rich_html(body),
        status=status,
        published_at=published_at,
        og_title=og_title.strip(),
        og_description=og_description.strip(),
        cover_image=cover_image,
    )
    record_audit(
        action="page.create",
        actor=actor,
        object_type="Page",
        object_id=page.pk,
        message=f"Página criada: {page.title}",
        ip_address=ip_address,
    )
    return page


@transaction.atomic
def update_page(
    *,
    page: Page,
    data: dict[str, Any],
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> Page:
    if "title" in data and data["title"]:
        page.title = data["title"].strip()
        page.slug = build_unique_slug(Page, page.title, exclude_pk=page.pk)
    if "summary" in data:
        page.summary = data["summary"].strip()
    if "body" in data:
        page.body = sanitize_rich_html(data["body"])
    if "status" in data and data["status"]:
        page.status = data["status"]
    if "published_at" in data and data["published_at"] is not None:
        page.published_at = data["published_at"]
    if "og_title" in data:
        page.og_title = data["og_title"].strip()
    if "og_description" in data:
        page.og_description = data["og_description"].strip()
    if cover_image is not None:
        page.cover_image = cover_image
    page.save()
    record_audit(
        action="page.update",
        actor=actor,
        object_type="Page",
        object_id=page.pk,
        message=f"Página atualizada: {page.title}",
        ip_address=ip_address,
    )
    return page


@transaction.atomic
def delete_page(*, page: Page, actor=None, ip_address: str | None = None) -> None:
    title = page.title
    page_id = page.pk
    page.delete()
    record_audit(
        action="page.delete",
        actor=actor,
        object_type="Page",
        object_id=page_id,
        message=f"Página removida: {title}",
        ip_address=ip_address,
    )


@transaction.atomic
def create_board_member(
    *,
    name: str,
    role: str,
    mandate_start,
    mandate_end,
    sort_order: int = 0,
    is_active: bool = True,
    photo=None,
    actor=None,
    ip_address: str | None = None,
) -> BoardMember:
    member = BoardMember.objects.create(
        name=name.strip(),
        role=role.strip(),
        mandate_start=mandate_start,
        mandate_end=mandate_end,
        sort_order=sort_order,
        is_active=is_active,
        photo=photo,
    )
    record_audit(
        action="board_member.create",
        actor=actor,
        object_type="BoardMember",
        object_id=member.pk,
        message=f"Membro da diretoria criado: {member.name}",
        ip_address=ip_address,
    )
    return member


@transaction.atomic
def update_board_member(
    *,
    member: BoardMember,
    data: dict[str, Any],
    photo=None,
    actor=None,
    ip_address: str | None = None,
) -> BoardMember:
    if "name" in data and data["name"]:
        member.name = data["name"].strip()
    if "role" in data and data["role"]:
        member.role = data["role"].strip()
    if "mandate_start" in data and data["mandate_start"] is not None:
        member.mandate_start = data["mandate_start"]
    if "mandate_end" in data and data["mandate_end"] is not None:
        member.mandate_end = data["mandate_end"]
    if "sort_order" in data and data["sort_order"] is not None:
        member.sort_order = data["sort_order"]
    if "is_active" in data:
        member.is_active = data["is_active"]
    if photo is not None:
        member.photo = photo
    member.save()
    record_audit(
        action="board_member.update",
        actor=actor,
        object_type="BoardMember",
        object_id=member.pk,
        message=f"Membro da diretoria atualizado: {member.name}",
        ip_address=ip_address,
    )
    return member


@transaction.atomic
def delete_board_member(*, member: BoardMember, actor=None, ip_address: str | None = None) -> None:
    name = member.name
    member_id = member.pk
    member.delete()
    record_audit(
        action="board_member.delete",
        actor=actor,
        object_type="BoardMember",
        object_id=member_id,
        message=f"Membro da diretoria removido: {name}",
        ip_address=ip_address,
    )


@transaction.atomic
def create_faq_theme(
    *,
    title: str,
    sort_order: int = 0,
    is_active: bool = True,
    actor=None,
    ip_address: str | None = None,
) -> FaqTheme:
    theme = FaqTheme.objects.create(
        title=title.strip(),
        sort_order=sort_order,
        is_active=is_active,
    )
    record_audit(
        action="faq_theme.create",
        actor=actor,
        object_type="FaqTheme",
        object_id=theme.pk,
        message=f"Tema de FAQ criado: {theme.title}",
        ip_address=ip_address,
    )
    return theme


@transaction.atomic
def update_faq_theme(
    *,
    theme: FaqTheme,
    data: dict[str, Any],
    actor=None,
    ip_address: str | None = None,
) -> FaqTheme:
    if "title" in data and data["title"]:
        theme.title = data["title"].strip()
    if "sort_order" in data and data["sort_order"] is not None:
        theme.sort_order = data["sort_order"]
    if "is_active" in data:
        theme.is_active = data["is_active"]
    theme.save()
    record_audit(
        action="faq_theme.update",
        actor=actor,
        object_type="FaqTheme",
        object_id=theme.pk,
        message=f"Tema de FAQ atualizado: {theme.title}",
        ip_address=ip_address,
    )
    return theme


@transaction.atomic
def delete_faq_theme(*, theme: FaqTheme, actor=None, ip_address: str | None = None) -> None:
    title = theme.title
    theme_id = theme.pk
    theme.delete()
    record_audit(
        action="faq_theme.delete",
        actor=actor,
        object_type="FaqTheme",
        object_id=theme_id,
        message=f"Tema de FAQ removido: {title}",
        ip_address=ip_address,
    )


@transaction.atomic
def create_faq_item(
    *,
    theme: FaqTheme,
    question: str,
    answer: str,
    sort_order: int = 0,
    is_published: bool = True,
    actor=None,
    ip_address: str | None = None,
) -> FaqItem:
    item = FaqItem.objects.create(
        theme=theme,
        question=question.strip(),
        answer=sanitize_rich_html(answer),
        sort_order=sort_order,
        is_published=is_published,
    )
    record_audit(
        action="faq_item.create",
        actor=actor,
        object_type="FaqItem",
        object_id=item.pk,
        message=f"Pergunta de FAQ criada: {item.question}",
        ip_address=ip_address,
    )
    return item


@transaction.atomic
def update_faq_item(
    *,
    item: FaqItem,
    data: dict[str, Any],
    actor=None,
    ip_address: str | None = None,
) -> FaqItem:
    if "theme" in data and data["theme"]:
        item.theme = data["theme"]
    if "question" in data and data["question"]:
        item.question = data["question"].strip()
    if "answer" in data:
        item.answer = sanitize_rich_html(data["answer"])
    if "sort_order" in data and data["sort_order"] is not None:
        item.sort_order = data["sort_order"]
    if "is_published" in data:
        item.is_published = data["is_published"]
    item.save()
    record_audit(
        action="faq_item.update",
        actor=actor,
        object_type="FaqItem",
        object_id=item.pk,
        message=f"Pergunta de FAQ atualizada: {item.question}",
        ip_address=ip_address,
    )
    return item


@transaction.atomic
def delete_faq_item(*, item: FaqItem, actor=None, ip_address: str | None = None) -> None:
    question = item.question
    item_id = item.pk
    item.delete()
    record_audit(
        action="faq_item.delete",
        actor=actor,
        object_type="FaqItem",
        object_id=item_id,
        message=f"Pergunta de FAQ removida: {question}",
        ip_address=ip_address,
    )
