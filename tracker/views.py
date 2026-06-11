import re
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import StatusSnapshot
from .fetcher import fetch_and_save, PASSPORT_STAGES

COLOR_MAP = {
    "blue": "#6366F1",
    "green": "#22C55E",
    "red": "#EF4444",
    "yellow": "#EAB308",
    "orange": "#F97316",
    "grey": "#9CA3AF",
    "gray": "#9CA3AF",
}

UID_RE = re.compile(r'^\d{10,30}$')


def index(request):
    uid = request.GET.get("uid", "").strip()

    # Redirect to clean URL if uid submitted via form POST
    if request.method == "POST":
        uid = request.POST.get("uid", "").strip()
        if uid:
            return redirect(f"/?uid={uid}")
        return redirect("/")

    latest = None
    history = []
    error = None
    all_uids = list(StatusSnapshot.objects.values_list("uid", flat=True).distinct().order_by("uid"))

    if uid:
        if not UID_RE.match(uid):
            error = "Некорректный номер отслеживания. Должен содержать только цифры (10–30 символов)."
        else:
            history = list(StatusSnapshot.objects.filter(uid=uid)[:50])
            latest = history[0] if history else None
            # Auto-fetch from API if this UID has never been checked
            if not history:
                snap, err = fetch_and_save(uid)
                if err:
                    error = f"Не удалось получить данные с сервера МИД: {err}"
                else:
                    latest = snap
                    history = [snap]

    status_color = "#6366F1"
    if latest and latest.passport_status_color:
        status_color = COLOR_MAP.get(latest.passport_status_color.lower(), "#6366F1")

    next_fetch = None
    from . import scheduler
    if scheduler._scheduler:
        job = scheduler._scheduler.get_job("hourly_fetch")
        if job:
            next_fetch = job.next_run_time

    return render(request, "tracker/index.html", {
        "uid": uid,
        "latest": latest,
        "history": history,
        "stages": PASSPORT_STAGES,
        "current_stage_id": latest.passport_status_id if latest else None,
        "status_color": status_color,
        "next_fetch": next_fetch,
        "total_checks": StatusSnapshot.objects.filter(uid=uid).count() if uid else 0,
        "all_uids": all_uids,
        "error": error,
    })


@csrf_exempt
def fetch_now(request):
    if request.method == "POST":
        uid = request.POST.get("uid", "").strip()
        if not uid:
            return JsonResponse({"ok": False, "error": "uid обязателен"})
        if not UID_RE.match(uid):
            return JsonResponse({"ok": False, "error": "Некорректный номер отслеживания"})
        snap, err = fetch_and_save(uid)
        if err:
            return JsonResponse({"ok": False, "error": err})
        return JsonResponse({
            "ok": True,
            "percent": snap.internal_status_percent,
            "status": snap.passport_status_name,
        })
    return JsonResponse({"ok": False, "error": "POST required"})
