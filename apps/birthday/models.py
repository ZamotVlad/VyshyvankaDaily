from django.db import models


class PollCounter(models.Model):
    """Анонімне опитування: лише лічильники відповідей, без жодних даних про людей."""

    key = models.SlugField("Питання", unique=True)
    yes = models.PositiveIntegerField("Так", default=0)
    no = models.PositiveIntegerField("Ні", default=0)
    updated_at = models.DateTimeField("Оновлено", auto_now=True)

    class Meta:
        verbose_name = "Опитування"
        verbose_name_plural = "Опитування"

    def __str__(self):
        return f"{self.key}: так {self.yes}, ні {self.no}"
