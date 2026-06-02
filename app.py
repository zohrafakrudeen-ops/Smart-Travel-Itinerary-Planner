from flask import Flask, render_template, request, jsonify, session
import pandas as pd
import os
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io

app = Flask(__name__)
app.secret_key = "stip_secret_key"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login")
def login_page():
    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return render_template("login.html")
    return render_template("dashboard.html")


@app.route("/itinerary")
def itinerary():
    if "user" not in session:
        return render_template("login.html")
    return render_template("itinerary.html")


@app.route("/rating")
def rating_page():
    if "user" not in session:
        return render_template("login.html")
    return render_template("rating.html")


@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    userid = data["userid"]
    password = str(data["password"])

    try:
        # Read CSV as strings to avoid dtype issues
        df = pd.read_csv("data/LOGIN.csv", dtype=str)

        # Case-insensitive user lookup
        user = df[df["USERID"].str.upper() == userid.upper()]

        if user.empty:
            return jsonify({
                "success": False,
                "message": "User not found"
            })

        stored_password = str(user.iloc[0]["PASSWORD"])

        if stored_password == password:
            session["user"] = userid
            return jsonify({
                "success": True
            })

        return jsonify({
            "success": False,
            "message": "Incorrect password"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        })


@app.route("/api/register", methods=["POST"])
def register():
    try:
        data = request.json
        userid = data["userid"]
        password = str(data["password"])
        rqn = data["rqn"]
        ran = str(data["ran"]).lower()

        # Read CSV as strings
        df = pd.read_csv("data/LOGIN.csv", dtype=str)

        existing = df[df["USERID"].str.upper() == userid.upper()]

        if not existing.empty:
            return jsonify({
                "success": False,
                "message": "Username already exists"
            })

        new_user = pd.DataFrame([{
            "USERID": userid,
            "PASSWORD": password,
            "RQN": rqn,
            "RAN": ran
        }])

        df = pd.concat([df, new_user], ignore_index=True)
        df.to_csv("data/LOGIN.csv", index=False)

        return jsonify({
            "success": True,
            "message": "Account created successfully"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        })


@app.route("/api/get-question", methods=["POST"])
def get_question():
    try:
        data = request.json
        userid = data["userid"]

        # Read CSV as strings
        df = pd.read_csv("data/LOGIN.csv", dtype=str)
        user = df[df["USERID"].str.upper() == userid.upper()]

        if user.empty:
            return jsonify({
                "success": False,
                "message": "User not found"
            })

        return jsonify({
            "success": True,
            "question": str(user.iloc[0]["RQN"])
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        })


@app.route("/api/reset-password", methods=["POST"])
def reset_password():
    try:
        data = request.json
        userid = data["userid"]
        answer = str(data["answer"]).lower().strip()
        new_password = str(data["new_password"])

        # Read CSV as strings - THIS IS THE KEY FIX
        df = pd.read_csv("data/LOGIN.csv", dtype=str)

        # Find the user (case-insensitive)
        user_index = df[df["USERID"].str.upper() == userid.upper()].index

        if len(user_index) == 0:
            return jsonify({
                "success": False,
                "message": "User not found"
            })

        idx = user_index[0]

        # Verify the security answer (case-insensitive)
        stored_answer = str(df.loc[idx, "RAN"]).strip().lower()

        if stored_answer != answer:
            return jsonify({
                "success": False,
                "message": "Incorrect answer"
            })

        # Update the password
        df.loc[idx, "PASSWORD"] = new_password

        # Save back to CSV file - NO dtype conversion here
        df.to_csv("data/LOGIN.csv", index=False)

        return jsonify({
            "success": True,
            "message": "Password updated successfully! You can now login with your new password."
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        })


@app.route("/api/cities", methods=["GET"])
def get_cities():
    city_folder = "data/CITIES"
    cities = []

    if not os.path.exists(city_folder):
        return jsonify([])

    for file in os.listdir(city_folder):
        if file.endswith(".csv"):
            city = file.replace(".csv", "")
            cities.append(city)

    return jsonify(cities)


@app.route("/api/attractions/<city>", methods=["GET"])
def get_attractions(city):
    try:
        file_path = f"data/CITIES/{city}.csv"

        if not os.path.exists(file_path):
            return jsonify({"error": "City not found"})

        df = pd.read_csv(file_path)
        return jsonify(df.to_dict(orient="records"))

    except Exception as e:
        return jsonify({
            "error": str(e)
        })


@app.route("/api/rating", methods=["POST"])
def rating():
    try:
        data = request.json
        rating_value = int(data["rating"])

        # Check if file exists, if not create it
        if not os.path.exists("data/GRAPH.H.csv"):
            default_df = pd.DataFrame({
                "RATING": [1, 2, 3, 4, 5],
                "NO. OF USERS": [0, 0, 0, 0, 0]
            })
            default_df.to_csv("data/GRAPH.H.csv", index=False)

        df = pd.read_csv("data/GRAPH.H.csv")
        row = df[df["RATING"] == rating_value]

        if not row.empty:
            idx = row.index[0]
            df.loc[idx, "NO. OF USERS"] += 1
            df.to_csv("data/GRAPH.H.csv", index=False)

            return jsonify({
                "success": True,
                "message": "Thank you for your rating!"
            })
        else:
            return jsonify({
                "success": False,
                "message": "Invalid rating value"
            })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        })


@app.route("/api/download-pdf", methods=["POST"])
def download_pdf():
    try:
        data = request.json
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer)
        styles = getSampleStyleSheet()
        content = []

        content.append(Paragraph("Smart Travel Itinerary Planner", styles["Title"]))
        content.append(Spacer(1, 12))

        for item in data:
            text = f"""
            Day {item.get('day', '1')}<br/>
            <b>{item.get('PLACENAME', 'N/A')}</b><br/>
            Entry Fee: {item.get('ENTRYFEE', 'N/A')}<br/>
            Open Hours: {item.get('OPENHOURS', 'N/A')}<br/>
            Duration: {item.get('DURATION', 'N/A')}<br/>
            Activities: {item.get('ACTIVITIES', 'N/A')}<br/><br/>
            """
            content.append(Paragraph(text, styles["BodyText"]))

        doc.build(content)
        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name="itinerary.pdf",
            mimetype="application/pdf"
        )

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        })


@app.route("/api/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"success": True, "message": "Logged out successfully"})


@app.route("/api/check-session", methods=["GET"])
def check_session():
    if "user" in session:
        return jsonify({"logged_in": True, "user": session["user"]})
    return jsonify({"logged_in": False})

@app.route("/api/ratings-data")
def ratings_data():

    df = pd.read_csv("data/GRAPH.H.csv")

    return jsonify({
        "ratings": df["RATING"].tolist(),
        "users": df["NO. OF USERS"].tolist()
    })

@app.route("/api/city-popularity")
def city_popularity():

    df = pd.read_csv("data/PREFERENCE.csv")

    return jsonify({
        "places": df["PLACENAME"].tolist(),
        "bookings": df["NO. OF BOOKINGS"].tolist()
    })

if __name__ == "__main__":
    app.run(debug=True)