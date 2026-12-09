from django.shortcuts import get_object_or_404, render

from .models import FAQCategory, StaticPage

# Посилання на банку Monobank: порожнє - кнопка «Банка відкривається»
MONOBANK_JAR_URL = "https://send.monobank.ua/jar/3BmXna4HJa"
MONOBANK_JAR_CARD = "4874 1000 2358 9925"
KOFI_URL = "https://ko-fi.com/vyshyvankadaily"


def support_view(request):
    return render(
        request,
        "pages/support.html",
        {
            "monobank_url": MONOBANK_JAR_URL,
            "monobank_card": MONOBANK_JAR_CARD,
            "kofi_url": KOFI_URL,
        },
    )


def about_view(request):
    return render(request, "pages/about.html")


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
