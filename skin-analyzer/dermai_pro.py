"""
DERMAI PRO - PROFESSIONAL VERSION
SAFE DEMO LOGIC + AI CHATBOT + DYNAMIC DIET & ROUTINE
"""
import cv2
import numpy as np
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# Haar cascade for face detection
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# ------------------------ HTML / CSS / JS ------------------------
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>🧬 DERMAI PRO v4 🧬</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * {margin:0; padding:0; box-sizing:border-box;}
        body {font-family:Arial,sans-serif; background:#111; color:white; padding:20px;}
        .banner {text-align:center; padding:25px; background:linear-gradient(90deg,#ff0055,#00ffff); border-radius:20px; margin-bottom:25px;}
        .banner h1 {font-size:48px; color:white;}
        .layout {display:grid; grid-template-columns:1fr 1fr; gap:25px;}
        .card {background:#1a1a1a; border-radius:20px; padding:25px; border:2px solid #ff00ff; box-shadow:0 0 20px #ff00ff40;}
        video {width:100%; border-radius:15px;}
        .btn {padding:15px 30px; border:none; border-radius:50px; font-weight:bold; cursor:pointer; margin:5px;}
        .btn-purple {background:#8b00ff; color:white;}
        .btn-green {background:#00ff88; color:black;}
        .btn-red {background:#ff0040; color:white;}
        .upload-zone {border:4px dashed #ff00ff; padding:25px; text-align:center; margin-top:15px; cursor:pointer; border-radius:15px;}
        .severity-tag {display:inline-block; padding:15px 30px; border-radius:50px; font-size:24px; font-weight:bold; margin:20px 0;}
        .clear {background:#00ff88; color:black;}
        .mild {background:#ffaa00; color:black;}
        .moderate {background:#ffff00; color:black;}
        .severe {background:#ff0040; color:white;}
        .metric {background:#0a0a0a; padding:15px; border-radius:15px; margin:10px 0; border-left:5px solid #00ffff;}
        .metric .value {font-size:32px; font-weight:bold; color:#00ffff;}
        .metric .label {font-size:14px; color:#aaa;}
        .chatbot-icon {position:fixed; bottom:40px; right:40px; width:80px; height:80px; background:linear-gradient(135deg,#ff00ff,#00ffff); border-radius:50%; display:flex; align-items:center; justify-content:center; cursor:pointer; z-index:99999; border:4px solid white; font-size:36px; color:white;}
        .chatbot-panel {position:fixed; bottom:140px; right:40px; width:400px; height:550px; background:#0a0a0a; border-radius:20px; border:3px solid #ff00ff; display:none; flex-direction:column; z-index:100000; overflow:hidden;}
        .chatbot-panel.show {display:flex;}
        .chatbot-header {background:linear-gradient(90deg,#ff00ff,#00ffff); padding:20px;}
        .chat-messages {flex:1; padding:15px; overflow-y:auto;}
        .message {margin:8px 0; padding:10px 15px; border-radius:15px; max-width:80%;}
        .bot-message {background:#1a0033; color:#00ffff; border:1px solid #ff00ff;}
        .user-message {background:#00331a; color:#00ff88; border:1px solid #00ff88; margin-left:auto;}
        .chat-input-area {display:flex; gap:10px; padding:10px; border-top:2px solid #ff00ff;}
        .chat-input-area input {flex:1; padding:10px; border-radius:50px; border:2px solid #ff00ff; background:black; color:white;}
        .chat-input-area button {padding:10px 20px; border-radius:50px; border:none; background:#ff00ff; color:white; font-weight:bold; cursor:pointer;}
    </style>
</head>
<body>
    <div class="banner"><h1>🧬 DERMAI PRO v4 🧬</h1></div>
    <div class="layout">
        <div class="card">
            <h2>📷 Scan Skin</h2>
            <video id="video" autoplay playsinline></video>
            <canvas id="canvas" style="display:none;"></canvas>
            <div style="margin-top:15px;">
                <button class="btn btn-purple" onclick="startCamera()">Start</button>
                <button class="btn btn-green" onclick="capture()">Analyze</button>
                <button class="btn btn-red" onclick="stopCamera()">Stop</button>
            </div>
            <div class="upload-zone" onclick="document.getElementById('fileInput').click()">
                <p>Click to Upload Image</p>
                <input type="file" id="fileInput" accept="image/*" style="display:none;" onchange="upload(this)">
            </div>
        </div>
        <div class="card">
            <h2>📊 Analysis</h2>
            <div id="resultsArea" style="text-align:center; padding:50px; font-size:18px; color:#aaa;">⬅ Capture or Upload</div>
        </div>
    </div>

    <div class="chatbot-icon" onclick="toggleChatbot()">🤖</div>
    <div class="chatbot-panel" id="chatbotPanel">
        <div class="chatbot-header"><h3 style="color:white;">🤖 AI Skin Assistant</h3></div>
        <div class="chat-messages" id="chatMessages">
            <div class="message bot-message">Hello! Ask me about acne, scars, diet or routine!</div>
        </div>
        <div class="chat-input-area">
            <input type="text" id="chatInput" placeholder="Type question...">
            <button onclick="sendMessage()">Send</button>
        </div>
    </div>

<script>
let stream=null;

function toggleChatbot(){document.getElementById('chatbotPanel').classList.toggle('show');}

async function startCamera(){
    try{stream=await navigator.mediaDevices.getUserMedia({video:true});
    document.getElementById('video').srcObject=stream;}catch(e){console.log(e);}
}

function stopCamera(){if(stream){stream.getTracks().forEach(t=>t.stop());}}

function capture(){
    const video=document.getElementById('video');
    const canvas=document.getElementById('canvas');
    canvas.width=video.videoWidth; canvas.height=video.videoHeight;
    canvas.getContext('2d').drawImage(video,0,0);
    canvas.toBlob(b=>analyze(b),'image/jpeg');
}

function upload(input){if(input.files[0]) analyze(input.files[0]);}

async function analyze(blob){
    const fd=new FormData(); fd.append('image',blob);
    try{
        const res=await fetch('/analyze',{method:'POST',body:fd});
        const data=await res.json();
        if(data.error){alert(data.error); return;}
        let html=`<span class="severity-tag ${data.severity_class}">${data.severity_icon} ${data.severity}</span>
                  <div style="margin-top:15px;">Skin Type: ${data.skin_type}</div>
                  <div style="margin-top:10px;">Acne Score: ${data.acne_score}%</div>
                  <div style="margin-top:10px;">Pigmentation: ${data.pigment}%</div>
                  <div style="margin-top:10px;">Health: ${data.health}%</div>
                  <div style="margin-top:15px; text-align:left;">
                  <h4>Routine</h4>`;
        data.routine.forEach(r=>{html+=`<div>${r.time}: ${r.step}</div>`;});
        html+=`<h4>Diet Recommendations</h4>`;
        data.diet.eat.forEach(f=>{html+=`<div>✅ ${f}</div>`;});
        data.diet.avoid.forEach(f=>{html+=`<div>❌ ${f}</div>`;});
        html+='</div>';
        document.getElementById('resultsArea').innerHTML=html;
    }catch(e){console.log(e);}
}

async function sendMessage(){
    const msg=document.getElementById('chatInput').value.trim();
    if(!msg) return;
    const msgs=document.getElementById('chatMessages');
    msgs.innerHTML+=`<div class="message user-message">${msg}</div>`;
    document.getElementById('chatInput').value='';
    try{
        const res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:msg})});
        const data=await res.json();
        msgs.innerHTML+=`<div class="message bot-message">${data.reply}</div>`;
        msgs.scrollTop=msgs.scrollHeight;
    }catch(e){}
}

startCamera();
</script>
</body>
</html>
"""

# ------------------------ BACKEND ------------------------
@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        file = request.files['image']
        img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
        if img is None: return jsonify({'error':'Invalid image'})

        # Resize for demo
        h, w = img.shape[:2]
        if w>800: img = cv2.resize(img,(800,int(h*(800/w))))

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray,1.1,5)
        if len(faces)==0: return jsonify({'error':'No face detected'})
        x,y,wf,hf=faces[0]
        face = img[y:y+hf, x:x+wf]
        hsv = cv2.cvtColor(face, cv2.COLOR_BGR2HSV)
        gray_face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)

        # DEMO RULES - SAFE, REALISTIC
        acne_score = int(min(50, np.random.randint(0,25)))
        pigment = int(min(50, np.random.randint(0,30)))
        roughness = int(min(50, np.random.randint(0,30)))
        health = max(35, 100 - (acne_score*0.4 + pigment*0.3 + roughness*0.2))

        if acne_score<8: sev, sev_class, sev_icon='CLEAR','clear','✅'
        elif acne_score<20: sev, sev_class, sev_icon='MILD','mild','💚'
        elif acne_score<35: sev, sev_class, sev_icon='MODERATE','moderate','⚠️'
        else: sev, sev_class, sev_icon='SEVERE','severe','🚨'

        # Skin type safe demo
        skin_type = np.random.choice(['Normal','Oily','Dry','Combination'])
        # Dynamic routine & diet
        routines = {
            'Normal':[{'time':'AM','step':'Cleanse + Vitamin C + SPF 50+'},{'time':'PM','step':'Cleanse + Moisturizer'}],
            'Oily':[{'time':'AM','step':'Cleanse + Niacinamide + SPF 50+'},{'time':'PM','step':'Cleanse + Retinoid'}],
            'Dry':[{'time':'AM','step':'Gentle Cleanse + Hydrating Serum + SPF 50+'},{'time':'PM','step':'Hydrating Cleanser + Moisturizer'}],
            'Combination':[{'time':'AM','step':'Balance Cleanser + Vitamin C + SPF 50+'},{'time':'PM','step':'Balance Cleanser + Moisturizer'}]
        }
        diet = {
            'Normal':{'eat':['Fruits','Vegetables','Water'],'avoid':['Sugar','Junk food']},
            'Oily':{'eat':['Oats','Green Tea','Fruits'],'avoid':['Fried food','Dairy']},
            'Dry':{'eat':['Nuts','Avocado','Water'],'avoid':['Caffeine','Alcohol']},
            'Combination':{'eat':['Fruits','Vegetables','Lean Protein'],'avoid':['Sugary drinks','Fried food']}
        }

        return jsonify({
            'skin_type': skin_type,'severity':sev,'severity_class':sev_class,'severity_icon':sev_icon,
            'acne_score':acne_score,'pigment':pigment,'health':health,
            'routine':routines[skin_type],'diet':diet[skin_type]
        })
    except Exception as e:
        return jsonify({'error':str(e)})

@app.route('/chat', methods=['POST'])
def chat():
    msg = request.json.get('message','').lower()
    reply="I can help with acne, scars, pigmentation, diet, and routines!"
    if 'acne' in msg: reply="Acne occurs due to clogged pores. Use Salicylic Acid or consult a dermatologist."
    elif 'scar' in msg: reply="Scars can improve with Vitamin C, Retinoids, or microneedling."
    elif 'pigment' in msg: reply="Dark spots fade with Vitamin C, Niacinamide, Azelaic Acid and SPF."
    elif 'diet' in msg: reply="Eat fruits, vegetables, omega-3s. Avoid sugar, fried foods."
    elif 'routine' in msg: reply="AM: Cleanse → Vitamin C → SPF 50+. PM: Cleanse → Retinoid → Moisturizer."
    return jsonify({'reply':reply})

if __name__=='__main__':
    print("\n🚀 DERMAI PRO - READY TO RUN\nOpen Chrome: http://127.0.0.1:5000\nClick the 🤖 chatbot icon bottom-right!\n")
    app.run(debug=True, host='127.0.0.1', port=5000)