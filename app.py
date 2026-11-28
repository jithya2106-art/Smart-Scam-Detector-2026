
from flask import Flask, render_template, request
import joblib
import re

app = Flask(__name__)

model = joblib.load("model.pkl")


# Suspicious URL Detection
def check_suspicious_url(message):

    urls = re.findall(r'https?://\S+|www\.\S+', message)

    suspicious_words = [
        "login", "verify", "free", "prize",
        "claim", "bank", "update", "gift"
    ]

    for url in urls:
        if any(word in url.lower() for word in suspicious_words):
            return "Suspicious URL Found ⚠️"

    if urls:
        return "URL Found - Check Before Clicking"

    return "No URL Found"


# Main Page
@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    message = ""
    risk_score = None
    explanation = ""
    safety_tip = ""
    url_result = ""

    if request.method == "POST":

        message = request.form["message"]

        prediction = model.predict([message])[0]

        lower_message = message.lower()

        # Tanglish Scam Detection
        tanglish_scam_words = [
            "free gift",
            "prize kidaichirukku",
            "link click",
            "otp sollunga",
            "registration fee",
            "job venuma",
            "panam anuppunga",
            "account block",
            "bank details",
            "cash prize",
            "udane click pannunga",
            "ungaluku parisu",
            "panam kidaikkum",
            "velai vaaippu",
            "otp share pannunga",
            "ungal account block",
            "ilavasa parisu",
            "munpanam seluthunga",
            "job confirm",
            "link open pannunga"
        ]

        if any(word in lower_message for word in tanglish_scam_words):
            prediction = "spam"

        # URL Analysis
        url_result = check_suspicious_url(message)

        result = prediction.upper()

        # Tanglish Explanation and Safety Tips
        if prediction == "job_scam":

            risk_score = 95
            explanation = "Indha message fake job offer-ah irukkalam. Panam ketka chance irukku."
            safety_tip = "Job kidaikka registration fee or advance amount pay pannadhinga."

        elif prediction == "phishing":

            risk_score = 90
            explanation = "Indha message unga personal details-ah thiruda try pannalam."
            safety_tip = "OTP, password, bank details yaar kittayum share pannadhinga."

        elif prediction == "spam":

            risk_score = 75
            explanation = "Indha message unwanted advertisement or scam message-ah irukkalam."
            safety_tip = "Theriyadha links-ah click pannadhinga."

        else:

            risk_score = 10
            explanation = "Indha message-la suspicious activity edhuvum identify aagala."
            safety_tip = "Theriyadha messages-ah namburathukku munnaadi verify pannunga."

    return render_template(
        "index.html",
        result=result,
        message=message,
        risk_score=risk_score,
        explanation=explanation,
        safety_tip=safety_tip,
        url_result=url_result
    )


if __name__ == "__main__":
    app.run(debug=True)
