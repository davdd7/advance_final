import time

from app import create_app
from dotenv import load_dotenv


load_dotenv()
time.sleep(15)
app = create_app()

if __name__ == "__main__":
    app.run()
