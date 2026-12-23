# Адреси праць, які відкриваються в журналах, архівах і музеях (перевірено 23.12.2026).
from django.db import migrations, models

URLS = {
    "Орьнек - Репрезентативний список нематеріальної культурної спадщини людства": (
        "https://ich.unesco.org/en/RL/"
        "ornek-a-crimean-tatar-ornament-and-knowledge-about-it-01601"
    ),
    "Сорочка жіноча, с. Кодаки, І пол. ХХ ст. (КН-22006): опис, схеми вишивки та крою": (
        "https://honchar.org.ua/collections/detail/1341"
    ),
    "Ареалогічні інтерпретації традиційного вбрання Якова Прилипка "
    "в контексті сучасних викликів": (
        "https://nasplib.isofts.kiev.ua/handle/123456789/209276"
    ),
    "Підгірські жіночі взористі сорочки": "https://nz.lviv.ua/archiv/2022-6/15.pdf",
    "Мереживо та в'язання у народному вбранні гуцулів Рахівщини кінця ХІХ - "
    "початку ХХІ століття: локальні особливості": ("https://nz.lviv.ua/archiv/2018-5/10.pdf"),
    "До питання про мотиви в орнаментиці ткацьких виробів українців Одещини": (
        "https://dspace.onu.edu.ua/bitstreams/ba3baca2-0c18-4c41-a9c6-8c28e01e5810/download"
    ),
    "Класифікація конструктивних елементів українських національних сорочок Поділля": (
        "https://elar.khmnu.edu.ua/handle/123456789/4853"
    ),
    "Полтавська традиційна вишивка": "https://elib.nakkkim.edu.ua/handle/123456789/470",
    "Унікальний досвід майстринь-вишивальниць Київщини": (
        "https://elibrary.kubg.edu.ua/688/1/A_Varyvonchik_KNUKIM_13.pdf"
    ),
    "Українська вишивка ХІХ - початку ХХ ст. на Катеринославщині": (
        "https://ir.nmu.org.ua/entities/publication/ab4773aa-2f59-4924-9e6e-c500c84f62ca"
    ),
    "Кримськотатарське декоративно-ужиткове мистецтво": "https://esu.com.ua/article-1525",
    "Український жіночий одяг Слобожанщини на початку ХХ ст.": (
        "https://jts.donnu.edu.ua/article/view/8348"
    ),
}


def forwards(apps, schema_editor):
    Source = apps.get_model("patterns", "Source")
    for name, url in URLS.items():
        Source.objects.filter(name=name, url="").update(url=url)


class Migration(migrations.Migration):
    dependencies = [("patterns", "0041_admin_labels")]

    operations = [
        migrations.AddField(
            model_name="source",
            name="url",
            field=models.URLField(
                blank=True,
                default="",
                help_text="Лише музей, науковий журнал чи архів, де працю можна відкрити.",
                max_length=300,
                verbose_name="Адреса",
            ),
            preserve_default=False,
        ),
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
