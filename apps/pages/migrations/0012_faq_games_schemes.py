from django.db import migrations

CATEGORY = ("Ігри й схеми", "Games and cross-stitch patterns")
ITEMS = [
    (
        "Чи є на сайті ігри?",
        "Так, п'ять коротких браузерних ігор про вишивку й ремесла: «Нитка», «Віночок», «Писанка», «Глечик» і «Павук». Вони безкоштовні й працюють на телефоні та комп'ютері без реєстрації, а наприкінці кожної лишається картинка, якою можна поділитися.",
        "Are there games on the site?",
        "Yes, five short browser games about embroidery and crafts: Nytka, Vinochok, Pysanka, Hlechyk and Pavuk. They are free and work on phones and computers without registration, and each one ends with a picture you can share.",
    ),
    (
        "Чи підходять ігри для дітей і уроків?",
        "Так. У них немає реклами, покупок і жорстокості, правила вміщаються в одне-два речення, а дані гравців ми не збираємо. Гру зручно показати на уроці про вишиванку чи українські ремесла.",
        "Are the games suitable for children and lessons?",
        "Yes. They have no ads, purchases or violence, the rules fit into a sentence or two, and we collect no data about players. A game works well in a lesson about the vyshyvanka or Ukrainian crafts.",
    ),
    (
        "Де взяти безкоштовну схему вишиванки?",
        "У розділі «Схеми». Там є схеми хрестиком з орнаментів усіх 27 регіонів, схема орнаменту дня і перетворення власного фото на схему. Сервіс підбирає нитки DMC, рахує мотки й дає PDF для друку.",
        "Where can I get a free vyshyvanka cross-stitch pattern?",
        "In the Patterns section. It has cross-stitch patterns from the ornaments of all 27 regions, a pattern of the ornament of the day and a tool that turns your own photo into a pattern. It picks DMC threads, counts skeins and gives you a printable PDF.",
    ),
    (
        "Чи можна вишивати й продавати вироби за вашими схемами?",
        "Вишивати за схемами для себе й у подарунок можна, PDF і PNG дозволено друкувати. Продавати самі схеми чи видавати їх за свої не можна, а про інше комерційне використання напишіть нам.",
        "Can I stitch and sell items made from your patterns?",
        "You may stitch the patterns for yourself or as a gift, and print the PDF and PNG files. You may not sell the patterns themselves or pass them off as your own; for other commercial use, write to us.",
    ),
    (
        "Чи завантажується моє фото на сервер, коли я роблю схему?",
        "Ні. Фото обробляється у вашому браузері й нікуди не надсилається, а позначки «вишито» зберігаються лише на вашому пристрої.",
        "Is my photo uploaded to the server when I make a pattern?",
        "No. The photo is processed in your browser and is not sent anywhere, and the \"stitched\" marks are stored only on your device.",
    ),
]


def add_items(apps, schema_editor):
    FAQCategory = apps.get_model("pages", "FAQCategory")
    FAQItem = apps.get_model("pages", "FAQItem")
    last = FAQCategory.objects.order_by("-order").values_list("order", flat=True).first() or 0
    category, _ = FAQCategory.objects.get_or_create(
        name_uk=CATEGORY[0],
        defaults={"name": CATEGORY[0], "name_en": CATEGORY[1], "order": last + 1},
    )
    for order, (q_uk, a_uk, q_en, a_en) in enumerate(ITEMS, start=1):
        FAQItem.objects.get_or_create(
            category=category,
            question_uk=q_uk,
            defaults={
                "question": q_uk,
                "answer": a_uk,
                "answer_uk": a_uk,
                "question_en": q_en,
                "answer_en": a_en,
                "order": order,
            },
        )


def remove_items(apps, schema_editor):
    apps.get_model("pages", "FAQCategory").objects.filter(name_uk=CATEGORY[0]).delete()


class Migration(migrations.Migration):
    dependencies = [("pages", "0011_admin_labels")]
    operations = [migrations.RunPython(add_items, remove_items)]
