from flask import Flask, request, jsonify
import json
import os
import razorpay

app = Flask(__name__)

# 🔐 Razorpay Keys (replace with yours)
KEY_ID = "rzp_test_xxxx"
KEY_SECRET = "xxxx"

client = razorpay.Client(auth=(KEY_ID, KEY_SECRET))

DB_FILE = "db.json"

# ================= DATABASE =================
def load_db():
    if not os.path.exists(DB_FILE):
        return {"users": {}, "bots": []}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ================= HOME (IMPORTANT FIX) =================
@app.route("/")
def home():
    return "Server Running ✅"

# ================= LOGIN =================
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data["email"]

    db = load_db()

    if email not in db["users"]:
        db["users"][email] = {"plan": "FREE"}

    save_db(db)

    return jsonify({"status": "ok"})

# ================= GET BOTS =================
@app.route("/bots", methods=["GET"])
def get_bots():
    db = load_db()
    return jsonify(db["bots"])

# ================= ADD BOT (ADMIN) =================
@app.route("/add_bot", methods=["POST"])
def add_bot():
    data = request.json

    if data.get("admin_key") != "ADMIN123":
        return jsonify({"error": "Unauthorized"})

    bot = {
        "name": data["name"],
        "desc": data["desc"],
        "code": data["code"]
    }

    db = load_db()
    db["bots"].append(bot)
    save_db(db)

    return jsonify({"status": "Bot added"})

# ================= CREATE ORDER =================
@app.route("/create_order", methods=["POST"])
def create_order():
    data = request.json

    order = client.order.create({
        "amount": data["amount"] * 100,
        "currency": "INR"
    })

    return jsonify({
        "order_id": order["id"],
        "key": KEY_ID
    })

# ================= VERIFY PAYMENT =================
@app.route("/verify", methods=["POST"])
def verify():
    data = request.json

    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": data["order_id"],
            "razorpay_payment_id": data["payment_id"],
            "razorpay_signature": data["signature"]
        })

        db = load_db()
        email = data["email"]
        plan = data["plan"]

        db["users"][email]["plan"] = plan
        save_db(db)

        return jsonify({"status": "ok"})

    except Exception as e:
        return jsonify({"status": "fail", "error": str(e)})

# ================= CHECK PLAN =================
@app.route("/plan", methods=["POST"])
def check_plan():
    data = request.json
    db = load_db()

    plan = db["users"].get(data["email"], {}).get("plan", "FREE")

    return jsonify({"plan": plan})

# ================= RUN =================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)