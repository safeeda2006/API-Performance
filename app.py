from flask import Flask, render_template, request, jsonify
import requests
import time

app = Flask(__name__)

history = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/check", methods=["POST"])
def check():
    url = request.json.get("url", "").strip()
    if not url.startswith("http"):
        url = "https://" + url

    try:
        start = time.time()
        resp = requests.get(url, timeout=10)
        duration = round((time.time() - start) * 1000)
        status = resp.status_code
        ok = status < 400
    except requests.exceptions.ConnectionError:
        duration = None
        status = "Connection Failed"
        ok = False
    except requests.exceptions.Timeout:
        duration = None
        status = "Timeout"
        ok = False
    except Exception as e:
        duration = None
        status = str(e)
        ok = False

    result = {
        "url": url,
        "status": status,
        "response_time": duration,
        "ok": ok
    }
    history.insert(0, result)
    if len(history) > 10:
        history.pop()

    return jsonify(result)

@app.route("/history")
def get_history():
    return jsonify(history)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
