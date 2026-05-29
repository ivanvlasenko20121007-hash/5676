from flask import Flask, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
import os
import stripe
import requests

load_dotenv()

app = Flask(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


@app.route("/")
def home():
    return HTML


# 🤖 AI
@app.route("/chat", methods=["POST"])
def chat():
    msg = request.json["message"]

    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":msg}]
    )

    return jsonify({"answer": res.choices[0].message.content})


# 💳 STRIPE
@app.route("/buy", methods=["POST"])
def buy():
    session = stripe.checkout.Session.create(
        mode="subscription",
        payment_method_types=["card"],
        line_items=[{
            "price_data":{
                "currency":"usd",
                "product_data":{"name":"AI Assistant"},
                "unit_amount":1000,
                "recurring":{"interval":"month"}
            },
            "quantity":1
        }],
        success_url="http://localhost:5000",
        cancel_url="http://localhost:5000"
    )

    return jsonify({"url": session.url})


# 📩 LEADS → TELEGRAM
@app.route("/lead", methods=["POST"])
def lead():
    data = request.json

    text = f"""
🔥 NEW LEAD
Name: {data['name']}
Business: {data['business']}
Contact: {data['contact']}
"""

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": text}
    )

    return {"ok": True}


if __name__ == "__main__":
    app.run(debug=True)
    if __name__ == "__main__":
        app.run(debug=True)