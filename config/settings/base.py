from pathlib import Path

import environ
from django.templatetags.static import static
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

# Шлях до кореня проєкту: config/settings/base.py -> 3 рівні вгору
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Ініціалізація environ
env = environ.Env(DEBUG=(bool, False), ALLOWED_HOSTS=(list, []))

# Читання .env файлу (якщо він існує, наприклад для локальної розробки)
environ.Env.read_env(BASE_DIR / ".env")

# Секретний ключ і режим дебагу тепер читаються зі змінних середовища
SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")
CANONICAL_HOST = env("CANONICAL_HOST", default="")
INDEXNOW_KEY = env("INDEXNOW_KEY", default="")

# Статистика відвідувань без cookies (Umami). Порожній ID - скрипт не підключається.
UMAMI_WEBSITE_ID = env("UMAMI_WEBSITE_ID", default="")
UMAMI_SCRIPT_URL = env("UMAMI_SCRIPT_URL", default="https://cloud.umami.is/script.js")
SITE_VERSION = "2.0.0"

CSRF_FAILURE_VIEW = "apps.core.views.csrf_failure"
LANGUAGE_COOKIE_SAMESITE = "Lax"
SECURE_CONTENT_TYPE_NOSNIFF = True

INSTALLED_APPS = [
    "unfold",
    "modeltranslation",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "django.contrib.sitemaps",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
    "anymail",
    # Кастомні застосунки проєкту
    "apps.core",
    "apps.accounts",
    "apps.patterns",
    "apps.blog",
    "apps.pages",
    "apps.games",
    "apps.schemes",
    "apps.birthday",
    "django_ckeditor_5",
]

MIDDLEWARE = [
    # Першими - щоб заголовки безпеки мали й редиректи (http->https, www, //)
    "apps.core.middleware.ContentSecurityPolicyMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.HideServerHeaderMiddleware",
    "apps.core.middleware.CanonicalHostMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",  # Обов'язково для i18n
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    # останнім: дописує OG/X-теги до gzip
    "apps.core.middleware.SocialMetaMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],  # Задаємо шлях до глобальних шаблонів
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.i18n",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.seo",
                "apps.core.context_processors.analytics",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# База даних: SQLite на старті (відповідно до ADR 2)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Мультимовність
LANGUAGE_CODE = "uk"  # Українська як основна

LANGUAGES = [
    ("uk", _("Ukrainian")),
    ("en", _("English")),
]

# Налаштування django-modeltranslation
MODELTRANSLATION_DEFAULT_LANGUAGE = "uk"
MODELTRANSLATION_LANGUAGES = ("uk", "en")
MODELTRANSLATION_CUSTOM_FIELDS = ("CKEditor5Field",)

LOCALE_PATHS = [
    BASE_DIR / "locale",
]

TIME_ZONE = "Europe/Kyiv"

USE_I18N = True
USE_TZ = True

# Статичні файли
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


SITE_ID = 1

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

# Автентифікація через пошту
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_EMAIL_VERIFICATION = "mandatory"

ANYMAIL = {
    "BREVO_API_KEY": env("BREVO_API_KEY", default=""),
}
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="noreply@vyshyvankadaily.live")


LOGIN_REDIRECT_URL = "patterns:home"


SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "APP": {
            "client_id": env("GOOGLE_CLIENT_ID", default=""),
            "secret": env("GOOGLE_CLIENT_SECRET", default=""),
            "key": "",
        },
        "SCOPE": ["profile", "email"],
        "AUTH_PARAMS": {"access_type": "online"},
    }
}


UNFOLD = {
    "SITE_TITLE": "VyshyvankaDaily - адміністрування",
    "SITE_HEADER": "VyshyvankaDaily",
    "SITE_URL": "/",
    "SITE_ICON": lambda request: static("logo/admin_icon.svg"),
    "SITE_LOGO": lambda request: static("logo/admin_icon.svg"),
    "DASHBOARD_CALLBACK": "apps.core.dashboard.dashboard_callback",
    "STYLES": [
        lambda request: static("css/admin_theme.css"),
    ],
    "COLORS": {
        "base": {
            "50": "oklch(97% 0.006 70)",
            "100": "oklch(93% 0.010 70)",
            "200": "oklch(87% 0.014 68)",
            "300": "oklch(80% 0.018 66)",
            "400": "oklch(74% 0.020 64)",
            "500": "oklch(68% 0.022 62)",
            "600": "oklch(50% 0.020 60)",
            "700": "oklch(38% 0.018 58)",
            "800": "oklch(28% 0.016 56)",
            "900": "oklch(20% 0.014 54)",
            "950": "oklch(15% 0.012 52)",
        },
        "primary": {
            "50": "oklch(96% 0.020 30)",
            "100": "oklch(91% 0.040 30)",
            "200": "oklch(83% 0.080 30)",
            "300": "oklch(74% 0.120 30)",
            "400": "oklch(64% 0.160 30)",
            "500": "oklch(56% 0.180 30)",
            "600": "oklch(48% 0.170 30)",
            "700": "oklch(41% 0.150 30)",
            "800": "oklch(34% 0.120 30)",
            "900": "oklch(28% 0.095 30)",
            "950": "oklch(20% 0.070 30)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "navigation": [
            {
                "title": "Контент дня",
                "items": [
                    {
                        "title": "Щоденні патерни",
                        "icon": "today",
                        "link": reverse_lazy("admin:patterns_dailypattern_changelist"),
                    },
                ],
            },
            {
                "title": "Довідники",
                "items": [
                    {
                        "title": "Регіони",
                        "icon": "map",
                        "link": reverse_lazy("admin:patterns_region_changelist"),
                    },
                    {
                        "title": "Мотиви",
                        "icon": "grid_view",
                        "link": reverse_lazy("admin:patterns_motif_changelist"),
                    },
                    {
                        "title": "Джерела",
                        "icon": "menu_book",
                        "link": reverse_lazy("admin:patterns_source_changelist"),
                    },
                ],
            },
            {
                "title": "Блог",
                "items": [
                    {
                        "title": "Статті",
                        "icon": "article",
                        "link": reverse_lazy("admin:blog_blogpost_changelist"),
                    },
                    {
                        "title": "Категорії статей",
                        "icon": "label",
                        "link": reverse_lazy("admin:blog_blogcategory_changelist"),
                    },
                    {
                        "title": "Автори",
                        "icon": "person_edit",
                        "link": reverse_lazy("admin:blog_author_changelist"),
                    },
                    {
                        "title": "Заявки на гостьові пости",
                        "icon": "inbox",
                        "link": reverse_lazy("admin:blog_guestpostsubmission_changelist"),
                        "badge": "apps.core.dashboard.pending_guest_posts_badge",
                    },
                ],
            },
            {
                "title": "Спільнота",
                "items": [
                    {
                        "title": "Користувачі",
                        "icon": "group",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                    },
                    {
                        "title": "Профілі",
                        "icon": "badge",
                        "link": reverse_lazy("admin:accounts_profile_changelist"),
                    },
                    {
                        "title": "Збережені патерни",
                        "icon": "bookmark",
                        "link": reverse_lazy("admin:patterns_savedpattern_changelist"),
                    },
                ],
            },
            {
                "title": "Сторінки",
                "items": [
                    {
                        "title": "Статичні сторінки",
                        "icon": "description",
                        "link": reverse_lazy("admin:pages_staticpage_changelist"),
                    },
                    {
                        "title": "Категорії FAQ",
                        "icon": "folder",
                        "link": reverse_lazy("admin:pages_faqcategory_changelist"),
                    },
                    {
                        "title": "Пункти FAQ",
                        "icon": "help",
                        "link": reverse_lazy("admin:pages_faqitem_changelist"),
                    },
                ],
            },
            {
                "title": "Інструменти сайту",
                "items": [
                    {
                        "title": "Опитування",
                        "icon": "how_to_vote",
                        "link": reverse_lazy("admin:birthday_pollcounter_changelist"),
                    },
                    {
                        "title": "Завантаження",
                        "icon": "download",
                        "link": reverse_lazy("admin:core_downloadcounter_changelist"),
                    },
                    {
                        "title": "Знак дня народження",
                        "icon": "cake",
                        "link": "/birthday/",
                    },
                    {
                        "title": "Схеми для вишивки",
                        "icon": "grid_on",
                        "link": "/schemes/",
                    },
                    {
                        "title": "Ігри",
                        "icon": "sports_esports",
                        "link": "/games/",
                    },
                    {
                        "title": "Сторінка донатів",
                        "icon": "favorite",
                        "link": "/support/",
                    },
                ],
            },
            {
                "title": "Система",
                "collapsible": True,
                "items": [
                    {
                        "title": "Вхід через Google",
                        "icon": "key",
                        "link": reverse_lazy("admin:socialaccount_socialapp_changelist"),
                    },
                    {
                        "title": "Акаунти Google користувачів",
                        "icon": "account_circle",
                        "link": reverse_lazy("admin:socialaccount_socialaccount_changelist"),
                    },
                    {
                        "title": "Email-адреси користувачів",
                        "icon": "mail",
                        "link": reverse_lazy("admin:account_emailaddress_changelist"),
                    },
                    {
                        "title": "Групи",
                        "icon": "shield_person",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                    {
                        "title": "Домен сайту",
                        "icon": "language",
                        "link": reverse_lazy("admin:sites_site_changelist"),
                    },
                ],
            },
        ],
    },
}


CKEDITOR_5_CONFIGS = {
    "default": {
        "toolbar": [
            "heading",
            "|",
            "bold",
            "italic",
            "|",
            "link",
            "|",
            "bulletedList",
            "numberedList",
            "|",
            "blockQuote",
            "|",
            "insertTable",
            "|",
            "sourceEditing",
        ],
        # H2 потрапляють у «Зміст» сторінки, H3 - ні.
        "heading": {
            "options": [
                {"model": "paragraph", "title": "Абзац", "class": "ck-heading_paragraph"},
                {
                    "model": "heading2",
                    "view": "h2",
                    "title": "Розділ H2 (у змісті)",
                    "class": "ck-heading_heading2",
                },
                {
                    "model": "heading3",
                    "view": "h3",
                    "title": "Підрозділ H3",
                    "class": "ck-heading_heading3",
                },
            ]
        },
    },
}

CKEDITOR_5_CUSTOM_CSS = "css/ckeditor5_admin_fix.css"
CKEDITOR_5_UPLOAD_FILE_TYPES = ["jpeg", "jpg", "png"]
CKEDITOR_5_MAX_FILE_SIZE = 5  # МБ

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

RATELIMIT_IP_META_KEY = "apps.core.utils.client_ip"

# Логи в stderr (heroku logs).
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "%(levelname)s %(name)s: %(message)s"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
        "null": {"class": "logging.NullHandler"},
    },
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        "django.request": {"level": "ERROR"},
        "django.security.DisallowedHost": {"handlers": ["null"], "propagate": False},
        "apps": {"level": "INFO"},
    },
}

# Дозволений перелік HTML-тегів/атрибутів для санітизації тіла статті:
# навмисно обмежений, не весь HTML5.
ALLOWED_BLOG_HTML_TAGS = [
    "p",
    "br",
    "strong",
    "em",
    "a",
    "ul",
    "ol",
    "li",
    "blockquote",
    "h2",
    "h3",
    "h4",
    "table",
    "thead",
    "tbody",
    "tr",
    "th",
    "td",
    "code",
    "pre",
    "figure",
    "figcaption",
    "img",
    "aside",
]
ALLOWED_BLOG_HTML_ATTRIBUTES = {
    "a": ["href", "title", "target", "rel"],
    "img": ["src", "alt", "width", "height", "loading", "decoding"],
    "figure": ["class"],
    "aside": ["class"],
}
