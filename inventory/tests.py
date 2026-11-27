
from rest_framework.test import APITestCase
from rest_framework import status


class ProductAPITest(APITestCase):

    def test_products_api_requires_authentication(self):
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_categories_api_requires_authentication(self):
        response = self.client.get("/api/categories/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_low_stock_api_requires_authentication(self):
        response = self.client.get("/api/products/low_stock/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
