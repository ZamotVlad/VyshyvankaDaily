from django.core.management.base import BaseCommand

from apps.core.links import external_status, hrefs, internal_problem


class Command(BaseCommand):
    help = "Шукає биті посилання в статтях і на сторінках регіонів (UA і EN)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--external", action="store_true", help="Також перевірити зовнішні посилання."
        )

    def handle(self, *args, **options):
        from apps.blog.models import BlogPost
        from apps.patterns.models import Region

        posts = BlogPost.objects.filter(status=BlogPost.Status.PUBLISHED)
        blog_slugs = set(posts.values_list("slug", flat=True))
        region_slugs = set(Region.objects.values_list("slug", flat=True))
        pages = [(f"/blog/{p.slug}/", p.body, p.body_en) for p in posts]
        pages += [
            (f"/regions/{r.slug}/", r.symbolism_description_uk, r.symbolism_description_en)
            for r in Region.objects.all()
        ]

        problems, external = [], {}
        for where, *bodies in pages:
            for body in bodies:
                for url in hrefs(body):
                    if url.startswith("/"):
                        issue = internal_problem(url, blog_slugs, region_slugs)
                        if issue:
                            problems.append((where, url, issue))
                    elif url.startswith("http"):
                        external.setdefault(url, where)

        if options["external"]:
            for url, where in external.items():
                status = external_status(url)
                if status is None or status >= 400:
                    problems.append((where, url, f"відповідь {status or 'немає'}"))

        for where, url, issue in problems:
            self.stdout.write(f"{where}  ->  {url}  ({issue})")
        checked = "внутрішні й зовнішні" if options["external"] else "внутрішні"
        if problems:
            self.stdout.write(self.style.WARNING(f"Битих посилань: {len(problems)} ({checked})."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Битих посилань немає ({checked})."))
