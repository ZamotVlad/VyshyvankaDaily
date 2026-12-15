from django.core.management.base import BaseCommand

from apps.core.indexnow import sitemap_urls, submit


class Command(BaseCommand):
    help = "Надсилає адреси в IndexNow: усі сторінки з мапи сайту (--all) або передані адреси."

    def add_arguments(self, parser):
        parser.add_argument("urls", nargs="*")
        parser.add_argument("--all", action="store_true", help="Усі адреси з sitemap.xml.")

    def handle(self, *args, **options):
        urls = list(options["urls"])
        if options["all"]:
            urls += sitemap_urls()
        if not urls:
            self.stdout.write("Немає адрес: передайте їх або --all.")
            return
        status = submit(urls)
        if status is None:
            self.stdout.write(
                self.style.WARNING("Не надіслано: немає INDEXNOW_KEY або помилка мережі.")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f"IndexNow: {len(set(urls))} адрес, відповідь {status}.")
            )
