from flask import Flask
from register import register_bp
from verify import verify_bp

app = Flask(__name__)
app.register_blueprint(register_bp)
app.register_blueprint(verify_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)