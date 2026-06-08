from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import atexit

_scheduler = None
_tracked_uids = set()


def _fetch_all():
    from .fetcher import fetch_and_save
    from .models import StatusSnapshot
    uids = set(StatusSnapshot.objects.values_list("uid", flat=True).distinct())
    for uid in uids:
        fetch_and_save(uid)


def start():
    global _scheduler
    if _scheduler and _scheduler.running:
        return

    _scheduler = BackgroundScheduler(timezone="Europe/Moscow")
    _scheduler.add_job(
        func=_fetch_all,
        trigger=IntervalTrigger(hours=1),
        id="hourly_fetch",
        name="Fetch all tracked UIDs every hour",
        replace_existing=True,
    )
    _scheduler.start()
    atexit.register(lambda: _scheduler.shutdown())
