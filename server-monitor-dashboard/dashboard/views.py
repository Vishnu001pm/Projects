from pathlib import Path
import shutil

from django.shortcuts import render
from .models import MetricSample

HOST_PROC = Path("/host/proc")
HOST_ROOT = Path("/host/root")


def read_host_metrics():
    # These paths are mounted read-only from the EC2 host by docker run.
    cpu_line = (HOST_PROC / "stat").read_text().splitlines()[0].split()
    cpu_values = [int(value) for value in cpu_line[1:]]
    cpu_total = sum(cpu_values)
    cpu_idle = cpu_values[3] + (cpu_values[4] if len(cpu_values) > 4 else 0)

    mem = {}
    for line in (HOST_PROC / "meminfo").read_text().splitlines():
        key, value = line.split(":", 1)
        mem[key] = int(value.strip().split()[0])  # kB
    total_mb = mem["MemTotal"] / 1024
    available_mb = mem.get("MemAvailable", mem["MemFree"]) / 1024
    used_mb = total_mb - available_mb
    memory_percent = (used_mb / total_mb * 100) if total_mb else 0

    uptime_seconds = float((HOST_PROC / "uptime").read_text().split()[0])

    disk = shutil.disk_usage(HOST_ROOT)
    disk_percent = disk.used / disk.total * 100 if disk.total else 0

    previous = MetricSample.objects.first()
    cpu_percent = 0
    if previous:
        total_delta = cpu_total - previous.cpu_total_ticks
        idle_delta = cpu_idle - previous.cpu_idle_ticks
        if total_delta > 0:
            cpu_percent = max(0, min(100, (total_delta - idle_delta) / total_delta * 100))

    sample = MetricSample.objects.create(
        cpu_percent=cpu_percent,
        memory_percent=memory_percent,
        memory_used_mb=used_mb,
        memory_total_mb=total_mb,
        disk_percent=disk_percent,
        disk_used_gb=disk.used / (1024 ** 3),
        disk_total_gb=disk.total / (1024 ** 3),
        uptime_seconds=uptime_seconds,
        cpu_total_ticks=cpu_total,
        cpu_idle_ticks=cpu_idle,
    )
    history = list(MetricSample.objects.order_by("-captured_at")[:20])
    history.reverse()

    return sample, history


def dashboard(request):
    try:
        current, history = read_host_metrics()
        error = None
    except Exception as exc:
        current, history = None, []
        error = f"Could not read host metrics: {exc}"

    return render(request, "dashboard/index.html", {
        "current": current,
        "history": history,
        "error": error,
    })
