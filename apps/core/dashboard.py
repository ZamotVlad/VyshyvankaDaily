from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count
from django.utils import timezone

from apps.birthday.models import PollCounter
from apps.blog.models import BlogPost, GuestPostSubmission
from apps.core.models import DownloadCounter
from apps.patterns.models import DailyPattern, Motif, Region, SavedPattern


def dashboard_callback(request, context):
    """Дані для дашборду адмінки."""
    User = get_user_model()
    week_ago = timezone.now() - timedelta(days=7)

    total_users = User.objects.count()
    new_users_week = User.objects.filter(date_joined__gte=week_ago).count()

    pending_guest_posts = GuestPostSubmission.objects.filter(
        review_status=GuestPostSubmission.ReviewStatus.NEW
    ).count()

    saved_by_region = (
        SavedPattern.objects.values("pattern__region__name")
        .annotate(total=Count("id"))
        .order_by("-total")[:10]
    )

    editorial_debt = (
        Region.objects.exclude(verification_status=Region.VerificationStatus.VERIFIED).count()
        + Motif.objects.exclude(verification_status=Motif.VerificationStatus.VERIFIED).count()
    )

    generation_errors = DailyPattern.objects.filter(
        generation_status=DailyPattern.GenerationStatus.FALLBACK
    ).count()

    recent_posts = BlogPost.objects.filter(status=BlogPost.Status.PUBLISHED).order_by(
        "-published_at"
    )[:5]

    draft_posts = BlogPost.objects.filter(status=BlogPost.Status.DRAFT).order_by("-updated_at")[:5]
    draft_posts_count = BlogPost.objects.filter(status=BlogPost.Status.DRAFT).count()

    poll = PollCounter.objects.filter(key="accessory").first()
    poll_total = (poll.yes + poll.no) if poll else 0

    context.update(
        {
            "vd_poll": poll,
            "vd_downloads": DownloadCounter.objects.filter(
                month=timezone.localdate().replace(day=1)
            )[:5],
            "vd_poll_total": poll_total,
            "vd_poll_yes_pct": round(poll.yes * 100 / poll_total) if poll_total else 0,
            "vd_total_users": total_users,
            "vd_new_users_week": new_users_week,
            "vd_pending_guest_posts": pending_guest_posts,
            "vd_saved_by_region": list(saved_by_region),
            "vd_editorial_debt": editorial_debt,
            "vd_generation_errors": generation_errors,
            "vd_recent_posts": recent_posts,
            "vd_draft_posts": draft_posts,
            "vd_draft_posts_count": draft_posts_count,
        }
    )
    return context


def pending_guest_posts_badge(request):
    count = GuestPostSubmission.objects.filter(
        review_status=GuestPostSubmission.ReviewStatus.NEW
    ).count()
    return count or None
