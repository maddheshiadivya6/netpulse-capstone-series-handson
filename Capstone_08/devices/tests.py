from django.contrib import admin
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from devices.admin import DeviceAdmin
from devices.management.commands.seed_devices import DEVICES
from devices.models import Device


class DeviceModelAdminTests(TestCase):
    def test_defaults_string_and_admin_registration(self):
        device = Device.objects.create(
            device_id="RTR-T01",
            device_name="Test Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="192.168.1.1",
            location="Chennai",
        )
        self.assertEqual(device.status, Device.Status.ONLINE)
        self.assertEqual(str(device), "RTR-T01 - Test Router")
        self.assertTrue(admin.site.is_registered(Device))
        self.assertIsInstance(admin.site._registry[Device], DeviceAdmin)

    def test_device_id_is_unique(self):
        Device.objects.create(
            device_id="RTR-T02",
            device_name="First Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="192.168.1.2",
            location="Bengaluru",
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Device.objects.create(
                    device_id="RTR-T02",
                    device_name="Duplicate Router",
                    device_type=Device.DeviceType.ROUTER,
                    ip_address="192.168.1.3",
                    location="Bengaluru",
                )


class DeviceDashboardTests(TestCase):
    def setUp(self):
        Device.objects.create(
            device_id="RTR-T11",
            device_name="Chennai Test Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="192.168.2.1",
            status=Device.Status.ONLINE,
            location="Chennai",
        )
        Device.objects.create(
            device_id="SWT-T12",
            device_name="Chennai Test Switch",
            device_type=Device.DeviceType.SWITCH,
            ip_address="192.168.2.2",
            status=Device.Status.OFFLINE,
            location="Chennai",
        )

    def test_dashboard_uses_live_orm_counts_and_admin_add_url(self):
        response = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_devices"], 2)
        self.assertEqual(response.context["online_count"], 1)
        self.assertEqual(response.context["offline_count"], 1)
        self.assertEqual(response.context["location_count"], 1)
        self.assertContains(response, reverse("admin:devices_device_add"))

    def test_inventory_combines_search_type_and_status_filters(self):
        response = self.client.get(
            reverse("devices:device_list"),
            {"search": "Chennai", "device_type": "Switch", "status": "Offline"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context["devices"], ["SWT-T12 - Chennai Test Switch"], transform=str)

    def test_inventory_has_empty_state(self):
        Device.objects.all().delete()
        response = self.client.get(reverse("devices:device_list"))
        self.assertContains(response, "No devices match these filters.")


class SeedDevicesTests(TestCase):
    def test_seed_is_idempotent_and_preserves_learner_records(self):
        Device.objects.create(
            device_id="CUSTOM-1",
            device_name="Learner-owned device",
            device_type=Device.DeviceType.SERVER,
            ip_address="10.0.0.5",
            location="Learner Lab",
        )
        from django.core.management import call_command

        call_command("seed_devices", verbosity=0)
        call_command("seed_devices", verbosity=0)
        self.assertEqual(Device.objects.count(), len(DEVICES) + 1)
        self.assertEqual(Device.objects.get(device_id="CUSTOM-1").device_name, "Learner-owned device")
        seed_ids = [row[0] for row in DEVICES]
        self.assertEqual(
            Device.objects.filter(device_id__in=seed_ids, status=Device.Status.ONLINE).count(), 11
        )
        self.assertEqual(
            Device.objects.filter(device_id__in=seed_ids, status=Device.Status.OFFLINE).count(), 4
        )