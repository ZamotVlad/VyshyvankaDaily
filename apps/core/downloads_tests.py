from datetime import date

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.core.downloads import allowed_files, file_key
from apps.core.models import DownloadCounter

FILE = "schemes/fony/ramka-z-vyshyvkoiu-1-a4.png"


class DownloadCounterTests(TestCase):
    def setUp(self):
        cache.clear()

    def send(self, name, **headers):
        return self.client.post("/stats/download/", {"file": name}, headers=headers)

    def test_counts_one_row_per_file_and_month(self):
        for _ in range(3):
            self.assertEqual(self.send(f"/static/{FILE}").status_code, 204)
        row = DownloadCounter.objects.get()
        self.assertEqual((row.file, row.total, row.month.day), (FILE, 3, 1))
        self.assertEqual(row.kind, "Рамка А4")

    def test_production_name_with_hash_is_the_same_file(self):
        self.assertEqual(
            file_key("/static/schemes/fony/ramka-z-vyshyvkoiu-1-a4.0123456789ab.png"), FILE
        )

    def test_second_download_costs_no_insert(self):
        self.send(f"/static/{FILE}")
        with self.assertNumQueries(1):
            self.assertEqual(self.send(f"/static/{FILE}").status_code, 204)

    def test_foreign_names_are_rejected(self):
        for name in ("", "/static/css/vd.css", "/static/../manage.py", "x" * 5000):
            self.assertEqual(self.send(name).status_code, 400, name[:40])
        self.assertFalse(DownloadCounter.objects.exists())

    def test_only_own_pages_and_post(self):
        self.assertEqual(self.client.get("/stats/download/").status_code, 405)
        response = self.send(f"/static/{FILE}", sec_fetch_site="cross-site")
        self.assertEqual(response.status_code, 403)

    def test_rate_limit(self):
        codes = [self.send(f"/static/{FILE}").status_code for _ in range(61)]
        self.assertEqual(codes[-1], 403)
        self.assertEqual(DownloadCounter.objects.get().total, 60)

    def test_whitelist_covers_every_download_link(self):
        for path in ("/schemes/fony/", "/en/schemes/fony/"):
            html = self.client.get(path).content.decode()
            links = {part.split('"', 1)[0] for part in html.split('href="/static/')[1:]}
            files = {name for name in links if name.endswith((".png", ".jpg")) and "fony/" in name}
            self.assertGreater(len(files), 60)
            self.assertLessEqual(files, allowed_files())
        self.assertEqual(sum(name.endswith(".pptx") for name in allowed_files()), 4)

    def test_no_personal_fields(self):
        fields = {f.name for f in DownloadCounter._meta.get_fields()}
        self.assertEqual(fields, {"id", "file", "month", "total"})

    def test_admin_shows_downloads(self):
        admin = get_user_model().objects.create_superuser("a@a.ua", "a@a.ua", "pass12345")
        self.client.force_login(admin)
        DownloadCounter.objects.create(file=FILE, month=date(2026, 12, 1), total=7)
        html = self.client.get(reverse("admin:core_downloadcounter_changelist")).content.decode()
        self.assertIn("ramka-z-vyshyvkoiu-1-a4.png", html)
        self.assertIn("12.2026", html)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
