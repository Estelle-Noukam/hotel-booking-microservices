from flask import Blueprint, request, jsonify
from datetime import datetime

booking_bp = Blueprint('bookings', __name__)

bookings = []
current_id = 1


def dates_overlap(start1, end1, start2, end2):
    return start1 < end2 and start2 < end1


@booking_bp.route('/bookings', methods=['POST'])
def create_booking():
    global current_id

    data = request.get_json()

    if not data:
        return jsonify({"error": "Requête JSON invalide"}), 400

    user_id = data.get("user_id")
    room_id = data.get("room_id")
    checkin_date = data.get("checkin_date")
    checkout_date = data.get("checkout_date")

    if not user_id or not room_id or not checkin_date or not checkout_date:
        return jsonify({"error": "Tous les champs sont obligatoires"}), 400

    try:
        requested_checkin = datetime.strptime(checkin_date, "%Y-%m-%d")
        requested_checkout = datetime.strptime(checkout_date, "%Y-%m-%d")
    except ValueError:
        return jsonify({"error": "Format de date invalide. Utiliser YYYY-MM-DD"}), 400

    if requested_checkin >= requested_checkout:
        return jsonify({"error": "La date de départ doit être après la date d'arrivée"}), 400

    for booking in bookings:
        if booking["room_id"] == room_id and booking["status"] == "confirmed":
            existing_checkin = datetime.strptime(booking["checkin_date"], "%Y-%m-%d")
            existing_checkout = datetime.strptime(booking["checkout_date"], "%Y-%m-%d")

            if dates_overlap(requested_checkin, requested_checkout, existing_checkin, existing_checkout):
                return jsonify({
                    "error": "Conflit de réservation : cette chambre est déjà réservée pour cette période"
                }), 409

    new_booking = {
        "id": current_id,
        "user_id": user_id,
        "room_id": room_id,
        "checkin_date": checkin_date,
        "checkout_date": checkout_date,
        "status": "confirmed"
    }

    bookings.append(new_booking)
    current_id += 1

    return jsonify(new_booking), 201


@booking_bp.route('/bookings', methods=['GET'])
def get_bookings():
    return jsonify(bookings), 200


@booking_bp.route('/bookings/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    for booking in bookings:
        if booking["id"] == booking_id:
            return jsonify(booking), 200

    return jsonify({"error": "Réservation non trouvée"}), 404


@booking_bp.route('/bookings/<int:booking_id>', methods=['DELETE'])
def delete_booking(booking_id):
    for booking in bookings:
        if booking["id"] == booking_id:
            booking["status"] = "cancelled"
            return jsonify({
                "message": "Réservation annulée",
                "booking": booking
            }), 200

    return jsonify({"error": "Réservation non trouvée"}), 404
