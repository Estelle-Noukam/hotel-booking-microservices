from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

users = []
current_id = 1

@auth_bp.route('/register', methods=['POST'])
def register():
    global current_id

    data = request.get_json()

    if not data:
        return jsonify({'error': 'Requête JSON invalide'}), 400

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not name or not email or not password:
        return jsonify({'error': 'Tous les champs sont obligatoires'}), 400

    for user in users:
        if user['email'] == email:
            return jsonify({'error': 'Email déjà utilisé'}), 409

    new_user = {
        'id': current_id,
        'name': name,
        'email': email,
        'password_hash': generate_password_hash(password),
        'role': 'client'
    }

    users.append(new_user)
    current_id += 1

    return jsonify({
        'message': 'Utilisateur créé avec succès',
        'user': {
            'id': new_user['id'],
            'name': new_user['name'],
            'email': new_user['email'],
            'role': new_user['role']
        }
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Requête JSON invalide'}), 400

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Email et mot de passe requis'}), 400

    for user in users:
        if user['email'] == email:
            if check_password_hash(user['password_hash'], password):
                return jsonify({
                    'message': 'Connexion réussie',
                    'user': {
                        'id': user['id'],
                        'name': user['name'],
                        'email': user['email'],
                        'role': user['role']
                    }
                }), 200
            return jsonify({'error': 'Mot de passe incorrect'}), 401

    return jsonify({'error': 'Utilisateur non trouvé'}), 404


@auth_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    for user in users:
        if user['id'] == user_id:
            return jsonify({
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'role': user['role']
            }), 200

    return jsonify({'error': 'Utilisateur non trouvé'}), 404
