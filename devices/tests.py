from django.contrib import admin
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase

from devices.models import Device


class DeviceModelTests(TestCase):
    def test_defaults_string_and_admin_registration(self):
        device = Device.objects.create(
            device_id="RTR-900",
            device_name="Test Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="10.0.0.1",
            location="Chennai",
        )
        self.assertEqual(device.status, Device.Status.ONLINE)
        self.assertEqual(str(device), "RTR-900 - Test Router")
        self.assertIn(Device, admin.site._registry)

    def test_device_id_is_unique(self):
        Device.objects.create(device_id="DUP", device_name="One", device_type="Router", ip_address="10.0.0.2", location="Chennai")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Device.objects.create(device_id="DUP", device_name="Two", device_type="Switch", ip_address="10.0.0.3", location="Mumbai")


class DashboardTests(TestCase):
    def test_dashboard_counts_are_database_derived(self):
        Device.objects.create(device_id="A", device_name="Router", device_type="Router", ip_address="10.0.0.4", status="Online", location="Chennai")
        Device.objects.create(device_id="B", device_name="Switch", device_type="Switch", ip_address="10.0.0.5", status="Offline", location="Mumbai")
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["totals"], {"total": 2, "online": 1, "offline": 1, "locations": 2})

    def test_inventory_search_filters_empty_and_add_device_link(self):
        Device.objects.create(device_id="RTR-X", device_name="Chennai Edge", device_type="Router", ip_address="10.1.0.1", status="Online", location="Chennai")
        self.assertEqual(self.client.get("/devices/?search=Chennai").context["devices"].count(), 1)
        self.assertEqual(self.client.get("/devices/?status=Offline").context["devices"].count(), 0)
        self.assertEqual(self.client.get("/devices/?device_type=Router").context["devices"].count(), 1)
        self.assertContains(self.client.get("/"), "/admin/devices/device/add/")
        self.assertContains(self.client.get("/devices/?search=none"), "No devices match")

    def test_seed_is_idempotent_and_preserves_existing_data(self):
        Device.objects.create(device_id="LEARNER", device_name="Mine", device_type="Server", ip_address="172.20.0.1", location="Learner")
        call_command("seed_devices")
        self.assertEqual(Device.objects.count(), 16)
        call_command("seed_devices")
        self.assertEqual(Device.objects.count(), 16)
        self.assertTrue(Device.objects.filter(device_id="LEARNER").exists())
