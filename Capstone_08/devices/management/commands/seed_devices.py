from django.core.management.base import BaseCommand

from devices.models import Device


DEVICES = [
    ("RTR-101", "Chennai Core Router", "Router", "192.168.80.11", "Online", "Chennai"),
    ("RTR-102", "Bengaluru Edge Router", "Router", "192.168.80.12", "Online", "Bengaluru"),
    ("RTR-103", "Hyderabad Branch Router", "Router", "192.168.80.13", "Online", "Hyderabad"),
    ("RTR-104", "Coimbatore WAN Router", "Router", "192.168.80.14", "Online", "Coimbatore"),
    ("RTR-105", "Mumbai Backup Router", "Router", "192.168.80.15", "Offline", "Mumbai"),
    ("SWT-201", "Chennai Access Switch", "Switch", "10.20.80.21", "Online", "Chennai"),
    ("SWT-202", "Bengaluru Distribution Switch", "Switch", "10.20.80.22", "Online", "Bengaluru"),
    ("SWT-203", "Hyderabad Floor Switch", "Switch", "10.20.80.23", "Online", "Hyderabad"),
    ("SWT-204", "Coimbatore Access Switch", "Switch", "10.20.80.24", "Online", "Coimbatore"),
    ("SWT-205", "Mumbai Core Switch", "Switch", "10.20.80.25", "Offline", "Mumbai"),
    ("SRV-301", "Chennai Application Server", "Server", "172.16.80.31", "Online", "Chennai"),
    ("SRV-302", "Bengaluru Database Server", "Server", "172.16.80.32", "Online", "Bengaluru"),
    ("SRV-303", "Hyderabad DNS Server", "Server", "172.16.80.33", "Online", "Hyderabad"),
    ("SRV-304", "Coimbatore File Server", "Server", "172.16.80.34", "Offline", "Coimbatore"),
    ("SRV-305", "Mumbai Monitoring Server", "Server", "172.16.80.35", "Offline", "Mumbai"),
]


class Command(BaseCommand):
    help = "Create the 15 NetPulse sample devices without changing existing records."

    def handle(self, *args, **options):
        created = 0
        for device_id, name, device_type, ip, status, location in DEVICES:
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
        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created}; existing {len(DEVICES) - created}; current total {Device.objects.count()}"
            )
        )