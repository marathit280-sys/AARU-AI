#!/usr/bin/env python3
"""AARU AI Marathi web app for Termux. Start with: python aaru_app.py"""
import json, os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

PORT = 8765

def api_key():
    value = os.environ.get('OPENAI_API_KEY', '').strip()
    if value:
        return value
    p = Path.home() / '.aaru.env'
    if p.exists():
        for line in p.read_text(encoding='utf-8').splitlines():
            if line.strip().startswith('OPENAI_API_KEY='):
                return line.split('=', 1)[1].strip().strip('"').strip("'")
    return ''

PAGE = r'''<!doctype html><html lang="mr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#03152f"><title>AARU AI</title><style>
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% 10%,#164b83,#041329 55%,#010713);color:#eef8ff;font-family:system-ui,sans-serif}.wrap{max-width:520px;margin:auto;padding:18px 14px}.top{display:flex;justify-content:space-between;align-items:center}.brand{font-size:30px;font-weight:850;color:#65e9ff;text-shadow:0 0 18px #00bfff}.status{border:1px solid #24dfff;border-radius:30px;padding:7px 12px;color:#9fffd5;font-size:13px}.panel{border:1px solid #1ccfff;border-radius:24px;box-shadow:0 0 22px #007dff55,inset 0 0 20px #087bff22;background:#041b39dd;padding:16px;margin-top:16px}.hero{text-align:center;min-height:230px;display:flex;flex-direction:column;align-items:center;justify-content:center}.orb{width:138px;height:138px;border-radius:50%;border:2px solid #66edff;box-shadow:0 0 25px #00cfff,inset 0 0 35px #087dff;background:radial-gradient(circle at 35% 30%,#c4ffff,#168bd4 30%,#08265e 68%);display:grid;place-items:center;font-size:60px;animation:pulse 3s infinite}@keyframes pulse{50%{box-shadow:0 0 42px #00cfff,inset 0 0 40px #087dff;transform:scale(1.03)}}h2{margin:12px 0 3px}.sub,.hint{color:#9ecce8;font-size:13px}.chat{height:220px;overflow:auto;display:flex;flex-direction:column;gap:10px}.msg{padding:10px 12px;border-radius:15px;max-width:90%;white-space:pre-wrap;line-height:1.4}.bot{background:#0b3761;border:1px solid #168dd0;align-self:flex-start}.user{background:#063e55;border:1px solid #00c9db;align-self:flex-end}.controls{display:flex;gap:8px;margin-top:12px}.controls input{min-width:0;flex:1;background:#031329;color:white;border:1px solid #168dd0;border-radius:14px;padding:12px;font-size:16px}.btn{background:linear-gradient(135deg,#087cc8,#05c9e8);border:0;color:#001326;border-radius:14px;padding:11px 14px;font-weight:800}.mic{width:74px;height:74px;border-radius:50%;font-size:28px;display:block;margin:16px auto 4px;box-shadow:0 0 22px #00cfff}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:9px}.tile{border:1px solid #167db8;border-radius:16px;background:#06254a;padding:13px;text-align:center}.hint{text-align:center;margin-top:10px}
</style></head><body><main class="wrap"><div class="top"><div class="brand">✦ AARU AI</div><div class="status">● तयार</div></div><section class="panel hero"><div class="orb">👩🏻‍💻</div><h2>नमस्कार! मी आरू आहे.</h2><div class="sub">तुमचा मराठी स्मार्ट असिस्टंट</div></section><section class="panel"><div id="chat" class="chat"><div class="msg bot">नमस्कार! मला मराठीत प्रश्न विचारा.</div></div><div class="controls"><input id="q" placeholder="इथे प्रश्न लिहा..."><button class="btn" id="send">पाठवा</button></div><button class="btn mic" id="mic">🎙️</button><div class="hint" id="hint">माइक दाबून बोला किंवा प्रश्न टाइप करा.</div></section><section class="panel grid"><div class="tile">💬 मराठी AI गप्पा</div><div class="tile">🎤 आवाज संवाद</div><div class="tile">👩🏻‍💻 3D डिझाइन संकल्पना</div><div class="tile">📱 Apps नियंत्रण पुढील टप्प्यात</div></section><div class="hint">AARU AI • स्थानिक चाचणी आवृत्ती</div></main><script>
const chat=document.getElementById('chat'),q=document.getElementById('q'),hint=document.getElementById('hint');function add(t,c){let d=document.createElement('div');d.className='msg '+c;d.textContent=t;chat.appendChild(d);chat.scrollTop=chat.scrollHeight}function speak(t){if(!window.speechSynthesis)return;let u=new SpeechSynthesisUtterance(t);u.lang='mr-IN';speechSynthesis.cancel();speechSynthesis.speak(u)}async function send(){let s=q.value.trim();if(!s)return;q.value='';add(s,'user');hint.textContent='आरू विचार करत आहे...';try{let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:s})});let d=await r.json();let a=d.answer||d.error||'उत्तर मिळाले नाही.';add(a,'bot');speak(a);hint.textContent='उत्तर मिळाले.'}catch(e){hint.textContent='सर्व्हरशी जोडणी झाली नाही.';add('Termux मधील AARU सर्व्हर सुरू आहे का तपासा.','bot')}}document.getElementById('send').onclick=send;q.addEventListener('keydown',e=>{if(e.key==='Enter')send()});let SR=window.SpeechRecognition||window.webkitSpeechRecognition;document.getElementById('mic').onclick=()=>{if(!SR){hint.textContent='या ब्राउझरमध्ये आवाज ओळख उपलब्ध नाही. प्रश्न टाइप करा.';return}let rec=new SR();rec.lang='mr-IN';rec.onstart=()=>hint.textContent='ऐकत आहे... बोला.';rec.onerror=()=>hint.textContent='माइक परवानगी किंवा भाषा उपलब्ध नाही.';rec.onresult=e=>{q.value=e.results[0][0].transcript;send()};rec.start()};
</script></body></html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/', '/index.html'):
            self.send_error(404); return
        b=PAGE.encode('utf-8'); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        if self.path != '/chat': self.send_error(404); return
        try:
            n=int(self.headers.get('Content-Length','0')); question=json.loads(self.rfile.read(n).decode('utf-8')).get('message','').strip()
            if not question: raise ValueError('प्रश्न रिकामा आहे.')
            key=api_key()
            if not key: raise ValueError('API Key ~/.aaru.env मध्ये सापडली नाही.')
            payload=json.dumps({'model':'gpt-4o-mini','messages':[{'role':'system','content':'तू आरू आहेस. नेहमी सोप्या, नम्र मराठी भाषेत उत्तर दे.'},{'role':'user','content':question}]}).encode()
            req=Request('https://api.openai.com/v1/chat/completions',data=payload,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            with urlopen(req,timeout=45) as resp: data=json.loads(resp.read().decode())
            result={'answer':data['choices'][0]['message']['content']}; status=200
        except HTTPError as e:
            result={'error':'OpenAI API त्रुटी आली. API खाते, बिलिंग आणि Key तपासा.'}; status=502
        except (URLError,TimeoutError): result={'error':'इंटरनेट कनेक्शन तपासा.'}; status=502
        except Exception as e: result={'error':str(e)}; status=400
        b=json.dumps(result,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self,fmt,*args): print('AARU:',fmt%args)

if __name__=='__main__':
    print('AARU AI सुरू आहे: Chrome मध्ये http://127.0.0.1:8765 उघडा')
    print('थांबवण्यासाठी CTRL+C दाबा.')
    HTTPServer(('127.0.0.1',PORT),Handler).serve_forever()
