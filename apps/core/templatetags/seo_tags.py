import json
import re

from django import template
from django.templatetags.static import static
from django.urls import reverse
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe
from django.utils.translation import gettext as _

from apps.patterns.templatetags.region_tags import region_lead

register = template.Library()

SITE_NAME = "VyshyvankaDaily"
# Як назву набирають у пошуку; на сайті пишемо лише разом.
ALT_NAMES = ["Vyshyvanka Daily", "Вишиванка Дейлі", "ВишиванкаДейлі"]
CONTACT_EMAIL = "vyshyvankadaily@gmail.com"
SAME_AS = ["https://ko-fi.com/vyshyvankadaily", "https://www.pinterest.com/vyshyvankadaily/"]
PERSON_SOURCE_TYPES = {"academic"}


def _script(data):
    """
    Безпечний вивід JSON-LD. Екранування <, > і & обов'язкове: без нього
    заголовок статті, що містить ці символи, розірве сам тег <script>.
    """
    payload = json.dumps(data, ensure_ascii=False)
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


def _home(request):
    return request.build_absolute_uri("/")


def _logo(request):
    return {
        "@type": "ImageObject",
        "url": request.build_absolute_uri(static("favicon/apple-touch-icon.png")),
        "width": 180,
        "height": 180,
    }


def _publisher(request):
    home = _home(request)
    return {
        "@type": "Organization",
        "@id": f"{home}#organization",
        "name": SITE_NAME,
        "alternateName": ALT_NAMES,
        "url": home,
        "logo": _logo(request),
    }


def _word_count(html):
    return len(strip_tags(html or "").split())


def _citations(sources):
    items = []
    for source in sources:
        entry = {"@type": "CreativeWork", "name": source.name}
        if source.author_or_institution:
            kind = "Person" if source.source_type in PERSON_SOURCE_TYPES else "Organization"
            entry["author"] = {"@type": kind, "name": source.author_or_institution}
        if source.publication_year:
            entry["datePublished"] = str(source.publication_year)
        if source.url:
            entry["url"] = source.url
        items.append(entry)
    return items


def _person_or_site(request, author):
    """Автор як Person з тим самим @id, що й на сторінці автора, або сайт."""
    if not author:
        return {"@type": "Organization", "name": SITE_NAME, "url": _home(request)}
    url = request.build_absolute_uri(reverse("blog:author_detail", args=[author.slug]))
    return {"@type": "Person", "name": author.name, "url": url, "@id": f"{url}#person"}


_SOURCES_RE = re.compile(r"<h2[^>]*>\s*(?:Джерела|Sources)\s*</h2>\s*<ul>(.*?)</ul>", re.S)


def _body_citations(html):
    """Пункти розділу «Джерела» статті як citation, без підписів до фото."""
    match = _SOURCES_RE.search(html or "")
    if not match:
        return []
    items = []
    for li in re.findall(r"<li>(.*?)</li>", match.group(1), re.S):
        name = " ".join(strip_tags(li).split())
        if name and not name.startswith(("Фото", "Photos", "Обкладинка", "Cover")):
            items.append({"@type": "CreativeWork", "name": name[:300]})
    return items


def _modified(request):
    """dateModified сторінки - та сама дата, що в мапі сайту."""
    from apps.core.sitemaps import UPDATED

    name = getattr(request.resolver_match, "view_name", "")
    name = {"schemes:region": "schemes:tool", "birthday:date": "birthday:index"}.get(name, name)
    # Блог має власну дату - найновішої статті, тут її немає.
    if name not in UPDATED or name.startswith("blog:"):
        return {}
    return {"dateModified": UPDATED[name].isoformat()}


@register.simple_tag(takes_context=True)
def jsonld_site(context):
    """Organization + WebSite - на кожній сторінці, з base.html."""
    request = context["request"]
    home = _home(request)
    organization = _publisher(request)
    organization["email"] = CONTACT_EMAIL
    organization["sameAs"] = SAME_AS
    data = {
        "@context": "https://schema.org",
        "@graph": [
            organization,
            {
                "@type": "WebSite",
                "@id": f"{home}#website",
                "url": home,
                "name": SITE_NAME,
                "alternateName": ALT_NAMES,
                "publisher": {"@id": f"{home}#organization"},
                "inLanguage": context.get("LANGUAGE_CODE", "uk"),
            },
        ],
    }
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_breadcrumbs(context, breadcrumbs):
    """
    BreadcrumbList із того самого джерела, що й видимі хлібні крихти
    (властивість .breadcrumbs на моделі) - жодного дублювання логіки.
    """
    request = context["request"]
    items = [
        {
            "@type": "ListItem",
            "position": 1,
            "name": _("Головна"),
            "item": request.build_absolute_uri("/"),
        }
    ]
    for i, crumb in enumerate(breadcrumbs or [], start=2):
        entry = {"@type": "ListItem", "position": i, "name": crumb["label"]}
        if crumb.get("url"):
            entry["item"] = request.build_absolute_uri(crumb["url"])
        items.append(entry)

    return _script(
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}
    )


@register.simple_tag(takes_context=True)
def jsonld_article(context, post):
    """BlogPosting для статті блогу."""
    request = context["request"]
    url = request.build_absolute_uri(request.path)
    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post.title,
        "url": url,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "publisher": _publisher(request),
    }

    # getattr замість прямого звернення: поля можуть називатись інакше,
    # ніж я пам'ятаю, і тег не повинен через це падати.
    excerpt = getattr(post, "excerpt", None)
    if excerpt:
        data["description"] = str(excerpt)

    words = _word_count(context.get("body") or getattr(post, "body", ""))
    if words:
        data["wordCount"] = words

    published = getattr(post, "published_at", None)
    if published:
        data["datePublished"] = published.isoformat()

    updated = getattr(post, "updated_at", None)
    if updated:
        data["dateModified"] = updated.isoformat()

    image = getattr(post, "cover_image_url", None)
    if image:
        data["image"] = image

    blog_author = getattr(post, "blog_author", None)
    author = getattr(post, "guest_author_name", None) or (blog_author.name if blog_author else None)
    data["author"] = {"@type": "Person" if author else "Organization", "name": author or SITE_NAME}
    if blog_author and not getattr(post, "guest_author_name", None):
        author_url = request.build_absolute_uri(
            reverse("blog:author_detail", args=[blog_author.slug])
        )
        data["author"]["url"] = author_url
        data["author"]["@id"] = f"{author_url}#person"

    sources = getattr(post, "sources", None)
    citations = _citations(sources.all()) if sources is not None else []
    citations = citations or _body_citations(context.get("body") or getattr(post, "body", ""))
    if citations:
        data["citation"] = citations

    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_person(context, author):
    """ProfilePage + Person для сторінки автора; @id збігається з author у статтях."""
    request = context["request"]
    url = request.build_absolute_uri(request.path)
    person = {"@type": "Person", "@id": f"{url}#person", "name": author.name, "url": url}
    if author.bio:
        person["description"] = author.bio
    if author.avatar_url:
        person["image"] = request.build_absolute_uri(author.avatar_url)
    if author.website_url:
        person["sameAs"] = [author.website_url]
    person["worksFor"] = {"@id": f"{_home(request)}#organization"}
    data = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "url": url,
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "mainEntity": person,
    }
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_region(context, region):
    """Article для сторінки регіону: текст про вишивку з джерелами як citation."""
    request = context["request"]
    url = request.build_absolute_uri(request.path)
    data = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": context.get("heading") or region.seo_title or region.name,
        "url": url,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "image": context.get("og_image") or request.build_absolute_uri(static("og/fallback.png")),
        "author": _person_or_site(request, context.get("site_author")),
        "publisher": _publisher(request),
        "about": {
            "@type": "Place",
            "name": region.name,
            "containedInPlace": {"@type": "Country", "name": _("Україна")},
        },
    }
    if region.seo_description:
        data["description"] = region.seo_description
    words = _word_count(context.get("body") or region.symbolism_description)
    if words:
        data["wordCount"] = words
    if region.created_at:
        data["datePublished"] = region.created_at.isoformat()
    if region.updated_at:
        data["dateModified"] = region.updated_at.isoformat()
    citations = _citations(region.sources.all())
    if citations:
        data["citation"] = citations
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_pattern(context, pattern):
    """ImageObject для згенерованого орнаменту дня (SVG)."""
    request = context["request"]
    region = pattern.region
    date = pattern.date.isoformat()
    data = {
        "@context": "https://schema.org",
        "@type": "ImageObject",
        "name": f"{region.name} - {date}",
        "caption": _("Орнамент дня: %(region)s, %(date)s") % {"region": region.name, "date": date},
        "url": request.build_absolute_uri(request.path),
        "contentUrl": request.build_absolute_uri(reverse("patterns:pattern_svg", args=[date])),
        "encodingFormat": "image/svg+xml",
        "datePublished": date,
        "creator": {"@type": "Organization", "name": SITE_NAME, "url": _home(request)},
        "contentLocation": {"@type": "Place", "name": region.name},
    }
    description = getattr(region, "seo_description", None) or region_lead(
        getattr(region, "symbolism_description", "")
    )
    if description:
        data["description"] = str(description)[:300]
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_symbols(context, page):
    """Article + DefinedTermSet для сторінки символів: кожен символ - окремий термін."""
    request = context["request"]
    url = request.build_absolute_uri(request.path)
    terms = [
        {
            "@type": "DefinedTerm",
            "@id": f"{url}#symbol-{term['key']}",
            "url": f"{url}#symbol-{term['key']}",
            "name": term["name"],
            "description": term["description"],
            "inDefinedTermSet": {"@id": f"{url}#symbols"},
        }
        for term in page["terms"]
    ]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": page["seo_title"],
                "description": page["seo_description"],
                "url": url,
                "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                "inLanguage": context.get("LANGUAGE_CODE", "uk"),
                "image": request.build_absolute_uri(
                    static(
                        f"og/symbols-{'en' if context.get('LANGUAGE_CODE') == 'en' else 'uk'}.png"
                    )
                ),
                "author": _person_or_site(request, context.get("site_author")),
                "publisher": _publisher(request),
                "about": {"@id": f"{url}#symbols"},
                "datePublished": page["date_published"],
                "dateModified": page["date_modified"],
                "citation": [{"@type": "CreativeWork", "name": s} for s in page["sources"]],
            },
            {
                "@type": "DefinedTermSet",
                "@id": f"{url}#symbols",
                "name": page["title"],
                "hasDefinedTerm": terms,
            },
        ],
    }
    return _script(data)


def _collection(context, name, entries, page_type="CollectionPage"):
    request = context["request"]
    return _script(
        {
            "@context": "https://schema.org",
            "@type": page_type,
            **_modified(request),
            "name": name,
            "url": context.get("canonical_url") or request.build_absolute_uri(request.path),
            "inLanguage": context.get("LANGUAGE_CODE", "uk"),
            "isPartOf": {"@id": f"{_home(request)}#website"},
            "mainEntity": {
                "@type": "ItemList",
                "numberOfItems": len(entries),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i,
                        "name": label,
                        "url": request.build_absolute_uri(path),
                    }
                    for i, (label, path) in enumerate(entries, 1)
                ],
            },
        }
    )


@register.simple_tag(takes_context=True)
def jsonld_regions(context, regions):
    """Мапа регіонів як CollectionPage зі списком 27 сторінок."""
    entries = [(r.name, reverse("patterns:region_detail", args=[r.slug])) for r in regions]
    return _collection(context, _("Карта вишиванок України: вишиванки по регіонах"), entries)


@register.simple_tag(takes_context=True)
def jsonld_blog(context, posts, name=""):
    """Сторінка блогу як CollectionPage зі списком статей на ній."""
    entries = [(p.title, reverse("blog:detail", args=[p.slug])) for p in posts]
    return _collection(context, name or _("Про вишиванку та українську культуру"), entries)


@register.simple_tag(takes_context=True)
def jsonld_about(context):
    request = context["request"]
    return _script(
        {
            "@context": "https://schema.org",
            "@type": "AboutPage",
            "name": _("Про нас"),
            "url": request.build_absolute_uri(request.path),
            "inLanguage": context.get("LANGUAGE_CODE", "uk"),
            "mainEntity": {"@id": f"{_home(request)}#organization"},
        }
    )


BRAND_SUFFIX = " - VyshyvankaDaily"
# Видима в пошуку частина: ~60 символів латиницею, кирилиця ширша.
TITLE_LIMIT = 60
TITLE_LIMIT_CYRILLIC = 55


@register.filter
def brand_title(title):
    """Суфікс бренду, лише якщо заголовок не стане довшим за видиму в пошуку частину."""
    title = str(title).strip()
    limit = TITLE_LIMIT_CYRILLIC if re.search("[а-яіїєґ]", title, re.I) else TITLE_LIMIT
    if "VyshyvankaDaily" in title or len(title) + len(BRAND_SUFFIX) > limit:
        return title
    return title + BRAND_SUFFIX


def _video_game(request, game):
    return {
        "@type": "VideoGame",
        "name": game["name"],
        "alternateName": game["alt_name"],
        "description": game["description"],
        "url": request.build_absolute_uri(game["url"]),
        "image": request.build_absolute_uri(static(game["preview"])),
        "genre": ["Arcade", "Casual"],
        "gamePlatform": "Web browser",
        "applicationCategory": "Game",
        "operatingSystem": "Any",
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "author": {"@type": "Organization", "name": SITE_NAME, "url": _home(request)},
    }


@register.simple_tag(takes_context=True)
def jsonld_games(context, games):
    """Каталог ігор: CollectionPage зі списком VideoGame."""
    request = context["request"]
    data = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        **_modified(request),
        "url": request.build_absolute_uri(request.path),
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "item": _video_game(request, g)}
                for i, g in enumerate(games, start=1)
            ],
        },
    }
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_game(context, game):
    request = context["request"]
    data = {"@context": "https://schema.org", **_video_game(request, game)}
    data["inLanguage"] = context.get("LANGUAGE_CODE", "uk")
    data.update(_modified(request))
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_scheme_tool(context):
    """Генератор схем: WebApplication."""
    request = context["request"]
    data = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        **_modified(request),
        "name": context.get("scheme_name") or _("Схеми для вишивки хрестиком"),
        "url": request.build_absolute_uri(request.path),
        "applicationCategory": "DesignApplication",
        "operatingSystem": "Any",
        "browserRequirements": "Requires JavaScript",
        "description": _(
            "Безкоштовний генератор схем для вишивки хрестиком: орнаменти 27 регіонів "
            "України, схема з фото, нитки DMC, мотки, розмір на канві й PDF."
        ),
        "featureList": [
            _("Схеми орнаментів 27 регіонів України"),
            _("Схема з фото чи малюнка"),
            _("Нитки DMC і кількість мотків"),
            _("Розмір вишивки, відріз канви, голка й п'яльця"),
            _("Редактор схеми з дзеркалами"),
            _("PDF для друку і PNG"),
            _("Позначки вишитого без реєстрації"),
        ],
        "isAccessibleForFree": True,
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "author": {"@type": "Organization", "name": SITE_NAME, "url": _home(request)},
    }
    return _script(data)


def _image_collection(context, images, extra=None):
    """CollectionPage зі списком картинок (назва, підпис, адреса) з автором і ліцензією."""
    request = context["request"]
    org = {"@type": "Organization", "name": SITE_NAME, "url": _home(request)}
    terms = request.build_absolute_uri(reverse("pages:terms"))
    text = context["t"]
    data = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        **_modified(request),
        "name": text["h1"],
        "description": text["description"],
        "url": request.build_absolute_uri(request.path),
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "isAccessibleForFree": True,
        "publisher": org,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(images),
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i,
                    "item": {
                        "@type": "ImageObject",
                        "name": name,
                        "caption": caption,
                        "contentUrl": request.build_absolute_uri(url),
                        "creator": org,
                        "creditText": SITE_NAME,
                        "copyrightNotice": SITE_NAME,
                        "license": terms,
                        "acquireLicensePage": terms,
                    },
                }
                for i, (name, caption, url) in enumerate(images, 1)
            ],
        },
    }
    return _script(data | (extra or {}))


@register.simple_tag(takes_context=True)
def jsonld_uzory(context):
    """Бібліотека узорів: ItemList із картинок."""
    return _image_collection(context, [(c["name"], c["alt"], c["image"]) for c in context["cards"]])


@register.simple_tag(takes_context=True)
def jsonld_fony(context):
    """Фони, рамки, PNG й листівки: ItemList із картинок."""
    images = [(c["name"], c["alt"], c["main"]["file"]) for c in context["items"]]
    images += [
        (c["alt"], c["alt"], c["file"])
        for c in context["ramky"] + context["pngs"] + context["cards"]
    ]
    return _image_collection(context, images)


@register.simple_tag(takes_context=True)
def jsonld_tattoo(context):
    """Ескізи тату: ItemList із картинок."""
    return _image_collection(context, [(c["name"], c["alt"], c["thumb"]) for c in context["items"]])


@register.simple_tag(takes_context=True)
def jsonld_calendar(context):
    """Календар: ItemList сторінок місяців і два PDF."""
    request = context["request"]
    files = [
        {
            "@type": "MediaObject",
            "name": pdf["label"],
            "description": pdf["note"],
            "encodingFormat": "application/pdf",
            "contentUrl": request.build_absolute_uri(pdf["url"]),
        }
        for pdf in (context["full"], context["one"])
    ]
    images = [(m["title"], m["alt"], m["file"]) for m in context["months"]]
    extra = {"temporalCoverage": str(context["year"]), "associatedMedia": files}
    return _image_collection(context, images, extra)


@register.simple_tag(takes_context=True)
def jsonld_strii(context):
    """Стрій: стаття з малюнком, часті питання й словничок."""
    request = context["request"]
    text = context["t"]
    url = request.build_absolute_uri(request.path)
    lang = context.get("LANGUAGE_CODE", "uk")
    terms = request.build_absolute_uri(reverse("pages:terms"))
    figure = {
        "@type": "ImageObject",
        "contentUrl": request.build_absolute_uri(context["figure"]),
        "caption": text["fig_alt"],
        "width": 1024,
        "height": 1536,
        "creator": _publisher(request),
        "creditText": SITE_NAME,
        "copyrightNotice": SITE_NAME,
        "license": terms,
        "acquireLicensePage": terms,
    }
    article = {
        "@type": "Article",
        "@id": f"{url}#article",
        "headline": text["h1"],
        "description": text["description"],
        "url": url,
        "mainEntityOfPage": url,
        "inLanguage": lang,
        "isAccessibleForFree": True,
        "datePublished": "2027-01-02",
        **_modified(request),
        "image": figure,
        "author": _publisher(request),
        "publisher": _publisher(request),
        "citation": text["sources"],
    }
    faq = {
        "@type": "FAQPage",
        "@id": f"{url}#faq",
        "inLanguage": lang,
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in text["faq"]
        ],
    }
    glossary = {
        "@type": "DefinedTermSet",
        "@id": f"{url}#glossary",
        "name": text["gloss_h"],
        "inLanguage": lang,
        "hasDefinedTerm": [
            {"@type": "DefinedTerm", "name": term, "description": desc}
            for term, desc in text["gloss"]
        ],
    }
    return _script({"@context": "https://schema.org", "@graph": [article, faq, glossary]})


@register.simple_tag(takes_context=True)
def jsonld_photos(context):
    """Старовинні вишиванки: ItemList фото з власним автором і ліцензією кожного."""
    request = context["request"]
    text = context["t"]
    items = []
    for i, p in enumerate(context["photos"], 1):
        image = {
            "@type": "ImageObject",
            "name": p["name"],
            "caption": p["alt"],
            "description": p["look"],
            "contentUrl": request.build_absolute_uri(p["image"]),
            "width": p["w"],
            "height": p["h"],
            "creditText": p["author"],
            "copyrightNotice": f"{p['author']}, {p['license_name']}",
            "license": p["license_url"],
            "acquireLicensePage": p["source_url"],
        }
        if p["author"] != p["unknown"]:
            kind = "Organization" if p["org"] else "Person"
            image["creator"] = {"@type": kind, "name": p["author"]}
        if p["place"]:
            image["contentLocation"] = {"@type": "Place", "name": p["place"]}
        items.append({"@type": "ListItem", "position": i, "item": image})
    data = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        **_modified(request),
        "name": text["h1"],
        "description": text["description"],
        "url": request.build_absolute_uri(request.path),
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "isAccessibleForFree": True,
        "publisher": {"@type": "Organization", "name": SITE_NAME, "url": _home(request)},
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(items),
            "itemListElement": items,
        },
    }
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_films(context):
    """Вишиті фільми: CollectionPage з VideoObject кожного фільму."""
    request = context["request"]
    text = context["t"]
    lang = context.get("LANGUAGE_CODE", "uk")
    publisher = {"@type": "Organization", "name": SITE_NAME, "url": _home(request)}
    page = request.build_absolute_uri(request.path)
    items = []
    for i, f in enumerate(context["films"], 1):
        video = {
            "@type": "VideoObject",
            "@id": f"{page}#{f['key']}",
            "name": f["name"],
            "description": f["about"],
            "thumbnailUrl": [request.build_absolute_uri(f["poster"]["big"])],
            "uploadDate": f["date"],
            "duration": f"PT{f['sec'] // 60}M{f['sec'] % 60}S",
            "embedUrl": f"https://www.youtube-nocookie.com/embed/{f['yt']}",
            "url": f["url"],
            "isFamilyFriendly": True,
            "isAccessibleForFree": True,
            "publisher": publisher,
        }
        items.append({"@type": "ListItem", "position": i, "item": video})
    data = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        **_modified(request),
        "name": text["h1"],
        "description": text["description"],
        "url": page,
        "inLanguage": lang,
        "isAccessibleForFree": True,
        "publisher": publisher,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(items),
            "itemListElement": items,
        },
    }
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_birthday(context):
    """Знак дня народження: WebApplication."""
    request = context["request"]
    data = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        **_modified(request),
        "name": _("Вишиванка дня народження"),
        "url": context.get("index_url") or request.build_absolute_uri(request.path),
        "applicationCategory": "DesignApplication",
        "operatingSystem": "Any",
        "browserRequirements": "Requires JavaScript",
        "description": _(
            "Генератор знака дня народження: кожна дата з 1900 по 2100 рік отримує свою "
            "розету хрестиком і вишиванку регіону з нею."
        ),
        "isAccessibleForFree": True,
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "author": {"@type": "Organization", "name": SITE_NAME, "url": _home(request)},
    }
    return _script(data)


@register.simple_tag(takes_context=True)
def jsonld_name(context):
    """Ім'я у вишиванці: WebApplication."""
    request = context["request"]
    data = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        **_modified(request),
        "name": _("Ім'я у вишиванці"),
        "url": request.build_absolute_uri(request.path),
        "applicationCategory": "DesignApplication",
        "operatingSystem": "Any",
        "browserRequirements": "Requires JavaScript",
        "description": _(
            "Генератор орнаменту з імені: кожна літера має свій мотив хрестиком, "
            "орнамент можна розшифрувати назад і вишити за схемою."
        ),
        "isAccessibleForFree": True,
        "inLanguage": context.get("LANGUAGE_CODE", "uk"),
        "author": {"@type": "Organization", "name": SITE_NAME, "url": _home(request)},
    }
    return _script(data)
