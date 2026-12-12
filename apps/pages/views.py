from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from .models import FAQCategory, StaticPage

# Посилання на банку Monobank: порожнє - кнопка «Банка відкривається»
MONOBANK_JAR_URL = "https://send.monobank.ua/jar/3BmXna4HJa"
KOFI_URL = "https://ko-fi.com/vyshyvankadaily"


def support_view(request):
    return render(
        request,
        "pages/support.html",
        {
            "monobank_url": MONOBANK_JAR_URL,
            "kofi_url": KOFI_URL,
        },
    )


def about_view(request):
    urls = {
        "regions_url": "patterns:region_list",
        "symbols_url": "patterns:symbols",
        "blog_url": "blog:list",
        "schemes_url": "schemes:tool",
        "games_url": "games:list",
        "support_url": "pages:support",
        "contact_url": "pages:contact",
    }
    return render(request, "pages/about.html", {k: reverse(v) for k, v in urls.items()})


def sources_view(request):
    return render(request, "pages/sources.html")


def terms_view(request):
    return render(request, "pages/terms.html")


def privacy_view(request):
    return render(request, "pages/privacy.html")


def contacts_view(request):
    """
    Статична сторінка без форми: для очікуваного обсягу звернень
    пошта зручніша за форму й адмінку.
    """
    return render(request, "pages/contact.html")


def static_page_view(request, slug):
    page = get_object_or_404(StaticPage, slug=slug)
    return render(request, "pages/static_page.html", {"page": page})


def faq_view(request):
    categories = FAQCategory.objects.prefetch_related("items").order_by("order")
    return render(request, "pages/faq.html", {"categories": categories})
