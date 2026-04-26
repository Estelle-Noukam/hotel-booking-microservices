from flask import Blueprint, request, jsonify
import requests
from datetime import datetime

search_bp = Blueprint('search', __name__)

ROOM_SERVICE_URL = "http://room-service:5002"
BOOKING_SERVICE_URL = "http://booking-service:5003"


def dates_overlap(start1, end1, start2, end2):
    return start1 < end2 and start2 < end1


@search_bp.route('/search', methods=['GET'])
def search_available_rooms():
    checkin_date = request.args.get("checkin_date")
    checkout_date = request.args.get("checkout_date")

    if not checkin_date or not checkout_date:
        return jsonify({"error": "checkin_date et checkout_date sont obligatoires"}), 400

    try:
        requested_checkin = datetime.strptime(checkin_date, "%Y-%m-%d")
        requested_checkout = datetime.strptime(checkout_date, "%Y-%m-%d")
    except ValueError:
        return jsonify({"error": "Format de date invalide. Utiliser YYYY-MM-DD"}), 400

    if requested_checkin >= requested_checkout:
        return jsonify({"error": "La date de départ doit être après la date d'arrivée"}), 400

    try:
        rooms_response = requests.get(f"{ROOM_SERVICE_URL}/rooms")
        bookings_response = requests.get(f"{BOOKING_SERVICE_URL}/bookings")
    except requests.exceptions.RequestException:
        return jsonify({"error": "Impossible de contacter les autres microservices"}), 500

    if rooms_response.status_code != 200:
        return jsonify({"error": "Erreur lors de la récupération des chambres"}), 500

    if bookings_response.status_code != 200:
        return jsonify({"error": "Erreur lors de la récupération des réservations"}), 500

    rooms = rooms_response.json()
    bookings = bookings_response.json()

    available_rooms = []

    for room in rooms:
        room_is_available = True

        for booking in bookings:
            if booking["room_id"] == room["id"] and booking["status"] == "confirmed":
                booked_checkin = datetime.strptime(booking["checkin_date"], "%Y-%m-%d")
                booked_checkout = datetime.strptime(booking["checkout_date"], "%Y-%m-%d")

                if dates_overlap(requested_checkin, requested_checkout, booked_checkin, booked_checkout):
                    room_is_available = False
                    break

        if room_is_available:
            available_rooms.append(room)

    return jsonify({
        "checkin_date": checkin_date,
        "checkout_date": checkout_date,
        "available_rooms": available_rooms
    }), 200
