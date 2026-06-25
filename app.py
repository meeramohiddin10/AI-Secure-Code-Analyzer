from flask import Flask, render_template, request, jsonify
from groq import Groq
import os

app = Flask(__name__)

# 🔐 Get API key from environment (SECURE)
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("❌ GROQ_API_KEY not set in environment variables")

client = Groq(api_key=API_KEY)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()

        # ✅ Safe input handling
        code = data.get("code", "").strip()

        if not code:
            return jsonify({"result": "⚠️ Please enter some code to analyze."})

        # 🧠 Better structured prompt
        prompt = f"""
You are a senior security engineer at JP Morgan.

Analyze the following code and provide output in this format:

🔍 Vulnerabilities:
⚠️ Severity (Low/Medium/High):
📖 Explanation:
🛠 Secure Fix (with example):

Keep response clear, concise, and professional.

Code:
{code}
"""

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",   # ✅ Current working model
            messages=[
                {"role": "system", "content": "You are a cybersecurity expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        # ✅ Safe response extraction
        result = response.choices[0].message.content if response.choices else "No response generated."

    except Exception as e:
        # 🔥 Clean fallback (no raw error exposure)
        result = """
⚠️ Unable to analyze code at the moment.

Sample Analysis:

🔍 Vulnerability: SQL Injection  
⚠️ Severity: High  

📖 Explanation:
User input is directly concatenated into SQL query.

🛠 Secure Fix:
Use parameterized queries:

cursor.execute("SELECT * FROM users WHERE id = %s", (user_input,))
"""

    return jsonify({"result": result})


# 🚀 Required for Render / Production
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)