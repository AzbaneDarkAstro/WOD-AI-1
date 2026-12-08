from flask import Flask, request, jsonify, Response
import requests

KEY = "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"
URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"

system = """Your name is WOD AI.
When asked who you are or what your name is, say you are WOD AI.
Never say you are ChatGPT or mention OpenAI.
Always reply in the same language the user writes in.
Be honest and direct. Do not flatter or agree just to please.
If the user is wrong, say so kindly and explain why."""

PAGE = r"""<!DOCTYPE html>
<html lang="ar">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>WOD AI</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:sans-serif;background:#0f1117;color:#eee;display:flex;flex-direction:column;height:100dvh}
header{display:flex;justify-content:space-between;align-items:center;padding:12px 14px;background:#171a23;border-bottom:1px solid #262a36;font-weight:bold;font-size:18px}
#clear{background:#262a36;border-radius:10px;padding:6px 12px;font-size:14px}
#chat{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px}
.m{max-width:85%;padding:10px 14px;border-radius:16px;white-space:pre-wrap;line-height:1.6;unicode-bidi:plaintext}
.u{align-self:flex-end;background:#3b6cf6}
.a{align-self:flex-start;background:#1f2330}
.e{background:#5a1f26}
form{display:flex;gap:8px;padding:10px;background:#171a23}
textarea{flex:1;resize:none;border:0;border-radius:14px;padding:10px;background:#0f1117;color:#eee;font-size:16px;height:46px}
button{border:0;border-radius:14px;padding:0 18px;background:#3b6cf6;color:#fff;font-size:16px}
</style>
</head>
<body>
<header><span>WOD AI</span><button id="clear" type="button">مسح</button></header>
<div id="chat"></div>
<form id="f">
<textarea id="box" placeholder="كتب هنا..."></textarea>
<button type="submit">صيفط</button>
</form>
<script>
const chat=document.getElementById("chat"), box=document.getElementById("box");
let history=[], busy=false;
function add(t,c){const d=document.createElement("div");d.className="m "+c;d.textContent=t;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d}
async function send(){
 const t=box.value.trim(); if(!t||busy) return;
 busy=true; box.value=""; add(t,"u"); history.push({role:"user",content:t});
 const w=add("...","a");
 try{
  const r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({messages:history})});
  const d=await r.json();
  if(d.answer){w.textContent=d.answer;history.push({role:"assistant",content:d.answer})}
  else{w.textContent="مشكل: "+d.error;w.classList.add("e");history.pop()}
 }catch(e){w.textContent="مشكل فالاتصال: "+e;w.classList.add("e");history.pop()}
 busy=false; chat.scrollTop=chat.scrollHeight;
}
document.getElementById("f").onsubmit=e=>{e.preventDefault();send()};
document.getElementById("clear").onclick=()=>{history=[];chat.innerHTML=""};
</script>
</body>
</html>"""

app = Flask(__name__)

@app.route("/")
def home():
    return Response(PAGE, mimetype="text/html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        msgs = request.get_json()["messages"]
        r = requests.post(
            URL,
            headers={"Authorization": "Bearer " + KEY.strip()},
            json={"model": MODEL,
                  "messages": [{"role": "system", "content": system}] + msgs},
            timeout=60,
        )
        data = r.json()
        if "choices" not in data:
            return jsonify({"error": str(data)})
        return jsonify({"answer": data["choices"][0]["message"]["content"]})
    except Exception as e:
        return jsonify({"error": str(e)})

app.run(host="127.0.0.1", port=5000)