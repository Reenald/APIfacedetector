from flask import Flask
from verify import verify_bp
from detect import detect_bp
from register import register_bp

app = Flask(__name__)
app.register_blueprint(verify_bp)
app.register_blueprint(detect_bp)
app.register_blueprint(register_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
