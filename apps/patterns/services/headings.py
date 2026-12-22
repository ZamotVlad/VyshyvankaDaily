"""H1 сторінок регіонів під реальні пошукові запити («орнамент вишиванки ...»)."""

HEADINGS = {
    "ar-krym": ("Кримська вишиванка й орнамент орьнек", "Crimean embroidery and ornek patterns"),
    "cherkaska-oblast": ("Черкаська вишиванка та її орнамент", "Cherkasy"),
    "chernihivska-oblast": ("Чернігівська вишиванка та її орнамент", "Chernihiv"),
    "chernivetska-oblast": ("Чернівецька вишиванка та буковинський орнамент", "Chernivtsi"),
    "dnipropetrovska-oblast": ("Орнамент вишиванки Дніпропетровщини", "Dnipropetrovsk"),
    "donetska-oblast": ("Орнамент вишиванки Донецької області", "Donetsk"),
    "ivano-frankivska-oblast": ("Орнамент вишиванки Івано-Франківської області", "Ivano-Frankivsk"),
    "kharkivska-oblast": ("Харківська вишиванка та її орнамент", "Kharkiv"),
    "khersonska-oblast": ("Херсонська вишиванка та її орнамент", "Kherson"),
    "khmelnytska-oblast": ("Орнамент вишиванки Хмельницької області", "Khmelnytskyi"),
    "kirovohradska-oblast": ("Орнамент вишиванки Кіровоградщини", "Kirovohrad"),
    "kyivska-oblast": ("Орнамент вишиванки Київщини", "Kyiv region"),
    "luhanska-oblast": ("Вишиті сорочки й вишиванка Луганщини", "Luhansk"),
    "lvivska-oblast": ("Орнамент вишиванки Львівської області", "Lviv"),
    "m-kyiv": ("Київська вишиванка та її орнамент", "Kyiv city"),
    "m-sevastopol": ("Вишиванка Севастополя та її орнамент", "Sevastopol"),
    "mykolaivska-oblast": ("Миколаївська вишиванка та її орнамент", "Mykolaiv"),
    "odeska-oblast": ("Одеська вишиванка та її орнамент", "Odesa"),
    "poltavska-oblast": ("Полтавська вишиванка та її орнамент", "Poltava"),
    "rivnenska-oblast": ("Орнамент вишиванки Рівненської області", "Rivne"),
    "sumska-oblast": ("Орнамент вишиванки Сумщини", "Sumy"),
    "ternopilska-oblast": ("Орнамент вишиванки Тернопільщини", "Ternopil"),
    "vinnytska-oblast": ("Орнамент вишиванки Вінниччини", "Vinnytsia"),
    "volynska-oblast": ("Волинська вишиванка та її орнамент", "Volyn"),
    "zakarpatska-oblast": ("Закарпатська вишиванка та її орнамент", "Zakarpattia"),
    "zaporizka-oblast": ("Орнамент вишиванки Запоріжжя", "Zaporizhzhia"),
    "zhytomyrska-oblast": ("Орнамент вишиванки Житомирщини", "Zhytomyr"),
}


def region_heading(region, lang):
    if region.slug not in HEADINGS:
        return region.seo_title or region.name
    uk, en = HEADINGS[region.slug]
    if lang != "en":
        return uk
    return en if "patterns" in en else f"{en} vyshyvanka patterns and embroidery"
