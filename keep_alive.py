from flask import Flask
from threading import Thread

# Create a Flask web server instance
app = Flask('')

@app.route('/')
def home():
    """Simple function to confirm the server is running."""
    return "Bot is running and alive!"

def run():
  """Starts the Flask server on port 8080."""
  # 0.0.0.0 is the host Replit needs to expose the service
  app.run(host='0.0.0.0',port=8080)

def keep_alive():  
  """Starts the web server in a background thread."""
  t = Thread(target=run)
  t.start()