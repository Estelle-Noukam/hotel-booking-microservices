from flask import Flask
from flask_cors import CORS
from routes import room_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(room_bp)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
