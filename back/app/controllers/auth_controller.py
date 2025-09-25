from flask import request, jsonify
from services.auth_service import authenticate

def login_controller():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    result = authenticate(email, password)
    return jsonify(result)
