import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    # Debug mati secara default. Nyalakan hanya di lokal: FLASK_DEBUG=1
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")