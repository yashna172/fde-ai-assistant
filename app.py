import os
 
from flask import Flask, render_template, request
from dotenv import load_dotenv
from google import genai
 
load_dotenv()
 
app = Flask(__name__)
 
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
SYSTEM_INSTRUCTION = "You are a helpful AI assistant for FDE learners."
 
 
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")
 
 
@app.route("/ask", methods=["POST"])
def ask_gemini():
    prompt = request.form.get("prompt", "").strip()
 
    if not prompt:
        return render_template("index.html", error="Please enter a question.")
 
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return render_template(
            "index.html",
            error="GEMINI_API_KEY is missing. Add it to your local .env file.",
            prompt=prompt,
        )
 
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=f"{SYSTEM_INSTRUCTION}\n\nUser question: {prompt}",
        )
        answer = response.text or "The model returned an empty response. Try again."
        return render_template("index.html", answer=answer, prompt=prompt)
    except Exception:
        # Keep secrets and provider details out of the browser response.
        app.logger.exception("Gemini request failed")
        return render_template(
            "index.html",
            error="Gemini request failed. Check the server terminal for details.",
            prompt=prompt,
        )
 
 
if __name__ == "__main__":
    # Debug mode is for local learning only. Do not use it in production.
    app.run(host="127.0.0.1", port=5000, debug=True)
