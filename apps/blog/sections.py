"""Розділи блогу з власною адресою: лише категорії, де вже є 4+ статті."""

from django.utils.translation import get_language

SECTIONS = {
    "history": {
        "uk": {
            "name": "Історія",
            "h1": "Історії вишивки різних країв і відомих українців",
            "title": "Історії вишивки: Гуцульщина, Буковина, Борщівщина",
            "description": (
                "Статті про вишивку Гуцульщини, Буковини й Борщівщини, брокарівські схеми, "
                "сорочки Франка й Лесі Українки. Факти - з музеїв і досліджень."
            ),
            "intro": (
                "У цих статтях вишивка показана через місце й час: чому борщівська сорочка "
                "чорна, як за гуцульською впізнавали село, що змінили схеми на обгортках мила "
                "і які вишиванки носили відомі українці. Дати, назви технік і музейні предмети "
                "звіряємо з каталогами, науковими працями й словами дослідників."
            ),
        },
        "en": {
            "name": "History",
            "h1": "Stories of Ukrainian embroidery, regions and famous people",
            "title": "Ukrainian embroidery stories: Hutsul, Bukovyna, Borshchiv",
            "description": (
                "Articles on Hutsul, Bukovynian and Borshchiv embroidery, Brocard patterns and "
                "the shirts of Ivan Franko and Lesia Ukrainka, checked with museum sources."
            ),
            "intro": (
                "These articles look at embroidery through place and time: why the Borshchiv "
                "shirt is black, how a Hutsul shirt gave away the village, what patterns printed "
                "on soap wrappers changed, and which vyshyvankas famous Ukrainians wore. Dates, "
                "technique names and museum pieces are checked against catalogues, research "
                "papers and interviews with specialists."
            ),
        },
    },
    "traditions": {
        "uk": {
            "name": "Традиції",
            "h1": "Рушники, дідух, павук та інші українські традиції",
            "title": "Українські традиції: рушник, дідух, різдвяний павук",
            "description": (
                "Статті про українські традиції й обрядові речі: вишиті та ткані рушники, "
                "різдвяний дідух і солом'яний павук, свята, на які одягають вишиванку."
            ),
            "intro": (
                "Вишивка жила не лише на сорочці. Тут зібрано статті про речі, без яких не "
                "обходилося весілля чи Святвечір: рушник, дідух, солом'яний павук. Пояснюємо, "
                "де їх ставили, з чого робили і що про їхнє значення кажуть етнологи, а що є "
                "лише переказом."
            ),
        },
        "en": {
            "name": "Traditions",
            "h1": "Rushnyk, didukh, straw spider and other Ukrainian traditions",
            "title": "Ukrainian traditions: rushnyk, didukh, Christmas spider",
            "description": (
                "Articles on Ukrainian traditions and ritual objects: embroidered and woven "
                "rushnyky, the Christmas didukh and straw spider, days for wearing a vyshyvanka."
            ),
            "intro": (
                "Embroidery was never only about shirts. Here are articles on the things a "
                "Ukrainian wedding or Christmas Eve could not do without: the rushnyk, the "
                "didukh, the straw spider. We explain where they stood, what they were made of, "
                "what ethnologists say about their meaning and what is only a legend."
            ),
        },
    },
}


def section(slug):
    texts = SECTIONS.get(slug)
    return texts and texts["en" if get_language() == "en" else "uk"]
