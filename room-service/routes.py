from flask import Blueprint, request, jsonify

room_bp = Blueprint('rooms', __name__)

rooms = []
current_id = 1

@room_bp.route('/rooms', methods=['POST'])
def create_room():
    global current_id

    data = request.get_json()

    hotel_id = data.get("hotel_id")
    type_room = data.get("type")
    price = data.get("price")
    capacity = data.get("capacity")

    new_room = {
        "id": current_id,
        "hotel_id": hotel_id,
        "type": type_room,
        "price": price,
        "capacity": capacity
    }

    rooms.append(new_room)
    current_id += 1

    return jsonify(new_room), 201


@room_bp.route('/rooms', methods=['GET'])
def get_rooms():
    return jsonify(rooms)


@room_bp.route('/rooms/<int:room_id>', methods=['GET'])
def get_room(room_id):

    for room in rooms:
        if room["id"] == room_id:
            return jsonify(room)

    return jsonify({"error": "Room not found"}), 404
