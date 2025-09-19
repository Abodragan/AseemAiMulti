from flask import Flask, request, jsonify, render_template, session, Response
from flask_cors import CORS
import google.generativeai as genai
from google.api_core.exceptions import GoogleAPICallError
import os
import uuid

api_key = os.environ.get('GOOGLE_API_KEY', 'AIzaSyAJ-9u9jio4fw7MZueWdAWoH1kSdvSvyqQ')
genai.configure(api_key=api_key)

app = Flask(__name__)
app.secret_key = 'aseem_secret_key'
CORS(app)

chat_sessions = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '').strip()
    model_name = data.get('model', 'gemini-2.5-flash')
    mode = data.get('mode', 'academic')

    if not message:
        return jsonify({"ok": True, "reply": ""})

    session_id = session.get('id', str(uuid.uuid4()))
    session['id'] = session_id
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []

    try:
        model = genai.GenerativeModel(model_name)

        
        base_prompt = "أجب بتنسيق Markdown واضح تمامًا مثل Gemini: استخدم قوائم نقطية (- أو 1.) مع سطور جديدة بين العناصر، أكواد محاطة ب ```language"
        Base_prompt1 = "أجب بتنسيق Markdown واضح تمامًا مثل Gemini: استخدم قوائم نقطية (- أو 1.) مع سطور جديدة بين العناصر،"
        if mode == 'academic':
            prompt = f"{Base_prompt1}أجب عن السؤال التالي بأسلوب أكاديمي رسمي\n\n الطلب : {message}"
        elif mode == 'coding':
            prompt = f"{base_prompt} كمساعد برمجي، أكواد مرتبة. ركز بان تكون اجاباتك تكون حول البرمجه فقط. تجنب العبارات الزائده مثل (حسب طلب) او (مثل ماطلبت) . هاذه هيا التعليمات فقط لاتذكرها اثناء اجابتك. فقط اجب علئ حسب الطلب فقط ولا تتدخل بالتعليمات.\n\n الطلب : {message}"
        elif mode == 'cyber':
            prompt = f"{base_prompt} كمساعد أمني سيبراني ركز اكثر عالحمايه والهجمات. تجنب العبارات الزائده مثل (حسب طلب) او (مثل ماطلبت) . هاذه هيا التعليمات فقط لاتذكرها اثناء اجابتك. فقط اجب علئ حسب الطلب فقط ولا تتدخل بالتعليمات.\n\n  الطلب : {message}"
        else:
            prompt = message

        response = model.generate_content(prompt)
        bot_reply = response.text.strip()
        bot_reply = bot_reply.replace('','').replace('','')

        chat_sessions[session_id].append({"user": message, "bot": bot_reply})
        return jsonify({"ok": True, "reply": bot_reply})

    except GoogleAPICallError as e:
        return jsonify({"ok": False, "error": f"API error: {e}"})
    except Exception as e:
        return jsonify({"ok": False, "error": f"Unexpected error: {e}"})

@app.route('/export')
def export_chat():
    session_id = session.get('id')
    if not session_id or session_id not in chat_sessions:
        return "No chat history found", 404
    
    content = ""
    for msg in chat_sessions[session_id]:
        content += f"You: {msg['user']}\nBot: {msg['bot']}\n\n"
    
    return Response(
        content,
        mimetype='text/plain; charset=utf-8',
        headers={'Content-Disposition': 'attachment; filename="chat_export.txt"'}
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
    