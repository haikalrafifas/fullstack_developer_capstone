"""Unit tests for authentication, dealership and car endpoints."""

from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

from .models import CarMake, CarModel

SAMPLE_DEALER = {
    "id": 1,
    "city": "El Paso",
    "state": "Texas",
    "st": "TX",
    "address": "3 Nova Court",
    "zip": "88563",
    "short_name": "Holdlamis",
    "full_name": "Holdlamis Car Dealership",
}
SAMPLE_REVIEW = {
    "id": 1,
    "name": "Alex Rivera",
    "dealership": 1,
    "review": "Fantastic services",
    "purchase": True,
    "purchase_date": "07/11/2024",
    "car_make": "Audi",
    "car_model": "A6",
    "car_year": 2020,
}


class DealershipApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="root", email="root" + chr(64) + "carsdealership.example"
        )
        self.user.set_password("Capstone2026!")
        self.user.save()

    def test_login_and_logout(self):
        res = self.client.post(
            "/djangoapp/login",
            data='{"userName": "root", "password": "Capstone2026!"}',
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "Authenticated")

        res = self.client.get("/djangoapp/logout")
        self.assertEqual(res.json()["status"], "Logged out")

    def test_registration(self):
        res = self.client.post(
            "/djangoapp/registration",
            data=(
                '{"userName": "newuser", "firstName": "Jane", "lastName": "Doe", '
                '"email": "jane.doe' + chr(64) + 'carsdealership.example", '
                '"password": "StrongPass2026!"}'
            ),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "Registered")
        self.assertTrue(User.objects.filter(username="newuser").exists())

    @patch("djangoapp.restapis.get_request")
    def test_get_dealers_and_filter(self, mock_get):
        mock_get.return_value = [SAMPLE_DEALER]
        res = self.client.get("/djangoapp/get_dealers")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["dealers"][0]["id"], 1)

        res = self.client.get("/djangoapp/get_dealers/Kansas")
        self.assertEqual(res.status_code, 200)
        mock_get.assert_called_with("/fetchDealers/Kansas")

    @patch("djangoapp.restapis.analyze_review_sentiments", return_value="positive")
    @patch("djangoapp.restapis.get_request")
    def test_reviews_include_sentiment(self, mock_get, mock_sentiment):
        mock_get.return_value = [SAMPLE_REVIEW]
        res = self.client.get("/djangoapp/reviews/dealer/1")
        payload = res.json()
        self.assertEqual(payload["reviews"][0]["sentiment"], "positive")
        mock_get.assert_called_with("/fetchReviews/dealer/1")

    def test_get_cars_seeds_catalog(self):
        res = self.client.get("/djangoapp/get_cars")
        self.assertEqual(res.status_code, 200)
        self.assertGreater(len(res.json()["CarModels"]), 0)
        self.assertGreater(CarMake.objects.count(), 0)
        self.assertGreater(CarModel.objects.count(), 0)
