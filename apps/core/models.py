from django.db import models
from slugify import slugify as translit_slugify


class TimeStampedModel(models.Model):
    """Абстрактна модель з полями часу створення й оновлення."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SlugModel(models.Model):
    """
    Абстрактна модель з ЧПУ-полем.

    Ручний slug - основний спосіб (ADR 1, DECISIONS.md).
    Якщо slug не заданий вручну - автоматична транслітерація один раз
    при першому збереженні, з поля-джерела (перевизначається в нащадку
    через `slug_source_field`).

    allow_unicode=False прописано ЯВНО (а не залишено на дефолт SlugField),
    щоб це рішення читалось у коді, а не малось на увазі:
    slug має складатись виключно з латинських символів незалежно від мови
    інтерфейсу, щоб уникнути потворного %-кодування в URL.
    """

    slug = models.SlugField(max_length=255, unique=True, blank=True, allow_unicode=False)

    slug_source_field = "name"

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            base_field = self.slug_source_field.removesuffix("_uk")
            source_value = getattr(self, self.slug_source_field, "") or getattr(
                self, base_field, ""
            )
            self.slug = translit_slugify(source_value)
        super().save(*args, **kwargs)


class DownloadCounter(models.Model):
    """Скільки разів файл завантажили за місяць. Без IP, кукі й інших даних про людей."""

    file = models.CharField("Файл", max_length=200)
    month = models.DateField("Місяць")
    total = models.PositiveIntegerField("Завантажень", default=0)

    class Meta:
        verbose_name = "Завантаження"
        verbose_name_plural = "Завантаження"
        ordering = ["-month", "-total"]
        constraints = [
            models.UniqueConstraint(fields=["file", "month"], name="download_file_month")
        ]

    def __str__(self):
        return f"{self.file}: {self.total}"

    @property
    def kind(self):
        name = self.file.rsplit("/", 1)[-1]
        if name.endswith(".pptx"):
            return "Презентація"
        if self.file.startswith("calendar/"):
            return "Календар"
        if name.endswith(".svg"):
            return "Ескіз тату"
        if name.startswith("ramka-"):
            return "Рамка А4"
        if name.endswith(".png"):
            return "PNG"
        return "Фон для телефона" if "1080x2340" in name else "Фон для комп'ютера"
