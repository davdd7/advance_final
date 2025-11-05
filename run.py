import time

from dotenv import load_dotenv

from app import create_app

load_dotenv()
time.sleep(15)
app = create_app()

if __name__ == "__main__":
    app.run()
