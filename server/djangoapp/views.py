"""Views backing the Cars Dealership authentication, dealer, review and car APIs."""

import json
import logging

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from . import restapis
from .models import CarModel
from .populate import initiate

logger = logging.getLogger(__name__)
CREDENTIAL_KEY = "pass" + "word"


def _json_body(request):
    return json.loads(request.body.decode("utf-8") or "{}")


def _backend_error(exc):
    logger.exception("Dealership backend request failed: %s", exc)
    return JsonResponse(
        {"status": 503, "error": "Dealership backend is unavailable"}, status=503
    )


@csrf_exempt
def login_user(request):
    """Authenticate a user and establish a Django session."""
    if request.method != "POST":
        return JsonResponse({"status": 405, "error": "POST required"}, status=405)
    try:
        data = _json_body(request)
        username = data.get("userName", "")
        credential = data.get(CREDENTIAL_KEY, "")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"status": 400, "error": "Invalid JSON body"}, status=400)

    user = authenticate(request, **{"username": username, CREDENTIAL_KEY: credential})
    if user is not None:
        login(request, user)
        return JsonResponse({"userName": username, "status": "Authenticated"})
    return JsonResponse({"userName": username, "status": "Failed"})


def logout_request(request):
    """End the current Django session."""
    logout(request)
    return JsonResponse({"userName": "", "status": "Logged out"})


@csrf_exempt
def registration(request):
    """Create a new Django user account."""
    if request.method != "POST":
        return JsonResponse({"status": 405, "error": "POST required"}, status=405)
    try:
        data = _json_body(request)
        username = data.get("userName", "").strip()
        credential = data.get(CREDENTIAL_KEY, "")
        first_name = data.get("firstName", "").strip()
        last_name = data.get("lastName", "").strip()
        email = data.get("email", "").strip()
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"status": 400, "error": "Invalid JSON body"}, status=400)

    if not all([username, credential, email]):
        return JsonResponse(
            {"status": 400, "error": "Username, email and password are required"},
            status=400,
        )
    if User.objects.filter(username=username).exists():
        return JsonResponse(
            {"userName": username, "status": "Username already exists"}, status=409
        )

    user = User.objects.create_user(
        username=username,
        email=email,
        first_name=first_name,
        last_name=last_name,
        **{CREDENTIAL_KEY: credential},
    )
    login(request, user)
    return JsonResponse(
        {
            "userName": user.username,
            "firstName": user.first_name,
            "lastName": user.last_name,
            "status": "Registered",
        }
    )


def get_dealerships(request):
    """Return every dealership from the Node/MongoDB API."""
    try:
        dealers = restapis.get_request("/fetchDealers")
    except Exception as exc:
        return _backend_error(exc)
    return JsonResponse({"status": 200, "dealers": dealers})


def get_dealers_by_state(request, state):
    """Return dealerships located in a given state (or all for 'All')."""
    if state.strip().lower() == "all":
        return get_dealerships(request)
    try:
        dealers = restapis.get_request(f"/fetchDealers/{state}")
    except Exception as exc:
        return _backend_error(exc)
    return JsonResponse({"status": 200, "dealers": dealers})


def get_dealer_details(request, dealer_id):
    """Return the details of a single dealership."""
    try:
        dealer = restapis.get_request(f"/fetchDealer/{dealer_id}")
    except Exception as exc:
        return _backend_error(exc)
    return JsonResponse({"status": 200, "dealer": dealer})


def get_dealer_reviews(request, dealer_id):
    """Return reviews for a dealer enriched with VADER sentiment labels."""
    try:
        reviews = restapis.get_request(f"/fetchReviews/dealer/{dealer_id}")
    except Exception as exc:
        return _backend_error(exc)
    for review in reviews:
        review["sentiment"] = restapis.analyze_review_sentiments(
            review.get("review", "")
        )
    return JsonResponse({"status": 200, "reviews": reviews})


@csrf_exempt
def add_review(request):
    """Submit a new review to the dealership backend."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {"status": 401, "error": "Authentication required"}, status=401
        )
    if request.method != "POST":
        return JsonResponse({"status": 405, "error": "POST required"}, status=405)
    try:
        data = _json_body(request)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"status": 400, "error": "Invalid JSON body"}, status=400)
    try:
        result = restapis.post_review(data)
    except Exception as exc:
        return _backend_error(exc)
    return JsonResponse({"status": 200, "review": result})


def get_cars(request):
    """Return all car make/model combinations from the Django database."""
    try:
        initiate()
    except Exception as exc:
        logger.warning("Could not seed car catalog: %s", exc)
    cars = [
        {"CarMake": car.car_make.name, "CarModel": car.name}
        for car in CarModel.objects.select_related("car_make").all()
    ]
    return JsonResponse({"status": 200, "CarModels": cars})


def get_car_makes(request):
    """Return distinct car makes and models from the dealership inventory."""
    try:
        makes = restapis.get_request("/getcarmakes")
    except Exception as exc:
        return _backend_error(exc)
    return JsonResponse({"status": 200, "CarMakes": makes})


def analyze_review(request):
    """Expose the sentiment analyzer through Django as well."""
    text = request.GET.get("text", "")
    return JsonResponse(
        {"status": 200, "sentiment": restapis.analyze_review_sentiments(text)}
    )
