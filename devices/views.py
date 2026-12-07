from django.db.models import Count, Q
from django.shortcuts import render

from devices.models import Device


def _filtered_devices(request):
    queryset = Device.objects.all()
    search = request.GET.get("search", "").strip()
    device_type = request.GET.get("device_type", "")
    status = request.GET.get("status", "")
    if search:
        queryset = queryset.filter(
            Q(device_name__icontains=search)
            | Q(device_id__icontains=search)
            | Q(ip_address__icontains=search)
            | Q(location__icontains=search)
        )
    if device_type in Device.DeviceType.values:
        queryset = queryset.filter(device_type=device_type)
    if status in Device.Status.values:
        queryset = queryset.filter(status=status)
    return queryset, {"search": search, "device_type": device_type, "status": status}


def dashboard(request):
    totals = Device.objects.aggregate(
        total=Count("id"),
        online=Count("id", filter=Q(status=Device.Status.ONLINE)),
        offline=Count("id", filter=Q(status=Device.Status.OFFLINE)),
        locations=Count("location", distinct=True),
    )
    return render(request, "devices/dashboard.html", {"totals": totals})


def device_list(request):
    devices, filters = _filtered_devices(request)
    return render(
        request,
        "devices/device_list.html",
        {"devices": devices, "filters": filters, "device_types": Device.DeviceType.choices, "statuses": Device.Status.choices},
    )
