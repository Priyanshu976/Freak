import os
import PyPDF2
from werkzeug.utils import secure_filename

from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector 
from werkzeug.security import generate_password_hash, check_password_hash
import markdown
from flask import jsonify

from ai_module.summarizer import generate_summary
from ai_module.sentiment import analyze_sentiment
from ai_module.keyword_extractor import extract_keywords
from ai_module.impact_classifier import classify_impact
from ai_module.preprocess import clean_text
from db import get_db_connection
from utils import extract_text
from ai_module.scheme_advisor import generate_scheme_advice
from ai_module.policy_analysis_ai import analyze_policy_with_ai


# -------------------------------------------------
# FLASK APP SETUP
# -------------------------------------------------
app = Flask(__name__)
app.secret_key = "policy_pulse_secret_key"

# -------------------------------------------------
# FILE UPLOAD CONFIG
# -------------------------------------------------
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# -------------------------------------------------
# DATABASE CONNECTION FUNCTION
# -------------------------------------------------
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="****",
        password="",
        database="policy_pulse_ai"
    )

# -------------------------------------------------
# HELPER FUNCTION (FILE VALIDATION)
# -------------------------------------------------
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# -------------------------------------------------
# HOME ROUTE
# -------------------------------------------------
@app.route('/')
def home():
    return redirect('/login')

# -------------------------------------------------
# USER REGISTRATION
# -------------------------------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        db = get_db_connection()
        cur = db.cursor()

        cur.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )

        db.commit()
        cur.close()
        db.close()

        return redirect('/login')

    return render_template('register.html')

# -------------------------------------------------
# USER LOGIN
# -------------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        db = get_db_connection()
        cur = db.cursor()

        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()

        cur.close()
        db.close()

        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['role'] = user[4]
            return redirect('/dashboard')

        return "Invalid Login Credentials"

    return render_template('login.html')

# -------------------------------------------------
# DASHBOARD
# -------------------------------------------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT p.title, a.summary, a.sentiment, a.keywords, a.impact_area
        FROM policies p
        JOIN policy_analysis a ON p.policy_id = a.policy_id
        WHERE p.user_id = %s
        """, (session['user_id'],))

    data = cur.fetchall()

    cur.close()
    conn.close()


    return render_template('dashboard.html', data=data)

# -------------------------------------------------
# POLICY ANALYSIS - LIST VIEW
# -------------------------------------------------
@app.route('/policy-analysis')
def policy_analysis():
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT p.policy_id, p.title, a.analyzed_at
        FROM policies p
        JOIN policy_analysis a ON p.policy_id = a.policy_id
        WHERE p.user_id = %s
        ORDER BY a.analyzed_at DESC
    """, (session['user_id'],))

    policies = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('policy-analysis.html', policies=policies)

# -------------------------------------------------
# POLICY ANALYSIS - DETAIL VIEW (AJAX)
# -------------------------------------------------
@app.route("/policy-analysis/<int:policy_id>")
def policy_analysis_detail(policy_id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT title, policy_text
        FROM policies
        WHERE policy_id = %s
    """, (policy_id,))
    row = cur.fetchone()
    cur.close()

    if not row:
        return jsonify({"error": "Not found"}), 404

    ai_result = analyze_policy_with_ai(row[1])
    html_result = markdown.markdown(ai_result, extensions=["extra"])

    return jsonify({
        "title": row[0],
        "analysis": html_result
    })

# -------------------------------------------------
# POLICY ANALYSIS - DELETE
# -------------------------------------------------
@app.route('/policy-analysis/delete/<int:policy_id>', methods=['POST'])
def delete_policy_analysis(policy_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur = conn.cursor()

    # Delete analysis first (FK safety)
    cur.execute("DELETE FROM policy_analysis WHERE policy_id = %s", (policy_id,))
    cur.execute(
        "DELETE FROM policies WHERE policy_id = %s AND user_id = %s",
        (policy_id, session['user_id'])
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect('/policy-analysis')

# -------------------------------------------------
# POLICY UPLOAD (STEP 6 – FULLY FIXED)
# -------------------------------------------------
@app.route('/upload_policy', methods=['GET', 'POST'])
def upload_policy():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        title = request.form['title']
        file = request.files['policy_file']

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # 🔹 DB connection
            conn = get_db_connection()
            cur = conn.cursor(buffered=True)

            # 🔹 Insert into policies table
            cur.execute(
                "INSERT INTO policies (user_id, title, file_path) VALUES (%s, %s, %s)",
                (session['user_id'], title, filepath)
            )
            conn.commit()
            policy_id = cur.lastrowid   # 🔥 VERY IMPORTANT

            # 🔹 Extract text from file
            text = extract_text(filepath)
            cleaned_text = clean_text(text)

            # 🔹 AI Analysis
            summary = generate_summary(cleaned_text)
            sentiment = analyze_sentiment(cleaned_text)
            keywords = ", ".join(extract_keywords(cleaned_text))
            impact = classify_impact(cleaned_text)

            # 🔹 Insert AI results
            cur.execute("""
                INSERT INTO policy_analysis
                (policy_id, summary, sentiment, keywords, impact_area)
                VALUES (%s, %s, %s, %s, %s)
            """, (policy_id, summary, sentiment, keywords, impact))
            conn.commit()

            cur.close()
            conn.close()

            return redirect('/dashboard')

        return "Invalid file type"

    return render_template('upload_policy.html')

# -------------------------------------------------
# AI ADVISOR GEMINI
# -------------------------------------------------
@app.route("/scheme-advisor", methods=["GET", "POST"])
def scheme_advisor():
    if 'user_id' not in session:
        return redirect('/login')

    advice = None  # IMPORTANT: define for both GET & POST

    if request.method == "POST":
        profile = {
            "age": request.form.get("age"),
            "gender": request.form.get("gender"),
            "income": request.form.get("income"),
            "occupation": request.form.get("occupation"),
            "state": request.form.get("state"),
            "area_type": request.form.get("area_type"),
            "need": request.form.get("need")
        }

        raw_advice = generate_scheme_advice(profile)

        # Convert Markdown → HTML (for clickable links)
        advice = markdown.markdown(raw_advice, extensions=["extra"])

    # ✅ ALWAYS return a response (for GET & POST)
    return render_template("scheme_advisor.html", advice=advice)

# -------------------------------------------------
# LOGOUT
# -------------------------------------------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# -------------------------------------------------
# RUN APPLICATION
# -------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
