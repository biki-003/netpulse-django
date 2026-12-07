from django.core.management.base import BaseCommand

from devices.models import Device

SEED = [
    ("RTR-101", "Chennai Core Router", "Router", "192.168.10.11", "Online", "Chennai"),
    ("RTR-102", "Bengaluru Branch Router", "Router", "192.168.10.12", "Offline", "Bengaluru"),
    ("RTR-103", "Hyderabad Edge Router", "Router", "192.168.10.13", "Online", "Hyderabad"),
    ("RTR-104", "Coimbatore Router", "Router", "192.168.10.14", "Online", "Coimbatore"),
    ("RTR-105", "Mumbai Router", "Router", "192.168.10.15", "Offline", "Mumbai"),
    ("SW-201", "Chennai Floor Switch", "Switch", "10.20.10.21", "Online", "Chennai"),
    ("SW-202", "Bengaluru Access Switch", "Switch", "10.20.10.22", "Online", "Bengaluru"),
    ("SW-203", "Hyderabad Distribution Switch", "Switch", "10.20.10.23", "Offline", "Hyderabad"),
    ("SW-204", "Coimbatore Lab Switch", "Switch", "10.20.10.24", "Online", "Coimbatore"),
    ("SW-205", "Mumbai Access Switch", "Switch", "10.20.10.25", "Online", "Mumbai"),
    ("SRV-301", "Chennai Application Server", "Server", "172.16.10.31", "Online", "Chennai"),
    ("SRV-302", "Bengaluru Database Server", "Server", "172.16.10.32", "Online", "Bengaluru"),
    ("SRV-303", "Hyderabad Backup Server", "Server", "172.16.10.33", "Offline", "Hyderabad"),
    ("SRV-304", "Coimbatore File Server", "Server", "172.16.10.34", "Online", "Coimbatore"),
    ("SRV-305", "Mumbai Monitoring Server", "Server", "172.16.10.35", "Online", "Mumbai"),
]


class Command(BaseCommand):
    help = "Create the 15 demo NetPulse devices without changing existing rows."

    def handle(self, *args, **options):
        created = existing = 0
        for device_id, name, device_type, ip, status, location in SEED:
            _, was_created = Device.objects.get_or_create(
                device_id=device_id,
                defaults={
                    "device_name": name,
                    "device_type": device_type,
                    "ip_address": ip,
                    "status": status,
                    "location": location,
                },
            )
            created += int(was_created)
            existing += int(not was_created)
        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created}; already existed {existing}; current total {Device.objects.count()}."
            )
        )
