from django.test import TestCase, Client
from django.urls import reverse
from .models import Asset, MaintenanceLog, User
import os


class AssetViewTests(TestCase):
    def setUp(self):
        # create a user that has manager privileges
        self.user = User.objects.create_user(username='mgr', password='pass')
        self.user.role = 'MANAGER'
        self.user.save()
        # create 12 assets for pagination
        for i in range(12):
            Asset.objects.create(name=f"T{i}", asset_type='LAPTOP', cost=10)
        self.client = Client()
        self.client.login(username='mgr', password='pass')

    def test_pagination_limits(self):
        response = self.client.get(reverse('asset-list'))
        self.assertEqual(response.status_code, 200)
        # should have 5 assets on first page
        self.assertEqual(len(response.context['assets']), 5)
        # second page should also exist
        resp2 = self.client.get(reverse('asset-list') + '?page=2')
        self.assertEqual(len(resp2.context['assets']), 5)

    def test_export_csv_content(self):
        response = self.client.get(reverse('export-assets-csv'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode().splitlines()
        # header plus 12 rows
        self.assertEqual(content[0], 'Asset Name,Type,Cost,Assigned User')
        self.assertEqual(len(content) - 1, 12)

    def test_add_maintenance_via_view(self):
        asset = Asset.objects.first()
        url = reverse('add-maintenance', kwargs={'asset_pk': asset.pk})
        form_data = {
            'service_date': '2025-01-01',
            'description': 'Fix keyboard',
            'cost': '25.00'
        }
        resp = self.client.post(url, form_data, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(MaintenanceLog.objects.filter(asset=asset, description='Fix keyboard').exists())
