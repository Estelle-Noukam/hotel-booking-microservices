from flask import Flask
from flask_cors import CORS
from routes import search_bp

app = Flask(__name__)
CORS(app)
app.config['JSON_AS_ASCII'] = False

app.register_blueprint(search_bp)

@app.route('/')
def home():
    return {"service": "search-service", "status": "running"}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5004, debug=True)
