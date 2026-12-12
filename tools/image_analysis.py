import base64,json,os,io,urllib.request,urllib.error
from PIL import Image
import numpy as np

def ask(prompt, photo=None):
    key=os.environ.get('GEMINI_API_KEY')
    if not key: raise RuntimeError('GEMINI_API_KEY 미설정')
    model=os.getenv('GEMINI_MODEL','gemini-2.5-flash-lite')
    parts=[{'text':prompt}]
    if photo: parts.append({'inline_data':{'mime_type':'image/jpeg','data':base64.b64encode(photo).decode()}})
    payload={'contents':[{'parts':parts}],'generationConfig':{'responseMimeType':'application/json'}}
    req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','x-goog-api-key':key})
    try:
        with urllib.request.urlopen(req,timeout=25) as r: result=json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError('Gemini HTTP '+str(e.code)) from None
    return json.loads(''.join(p.get('text','') for p in result['candidates'][0]['content']['parts'] if not p.get('thought')))
def analyze_image(photo, use_ai):
    if use_ai: return ask('사진의 색감, 밝기, 사물, 상황, 분위기를 관찰해 한국어 JSON으로 반환: keywords (문자열), category (문자열). 실제 감정은 단정하지 마.',photo)
    a=np.asarray(Image.open(io.BytesIO(photo)).convert('RGB').resize((64,64)),dtype=float)
    brightness=a.mean(); rgb=a.mean(axis=(0,1)); tone='따뜻한' if rgb[0]>rgb[2]+10 else '차가운' if rgb[2]>rgb[0]+10 else '중립적인'
    return {'keywords':f'{tone} 색감, '+('밝은' if brightness>150 else '어두운' if brightness<85 else '중간 밝기')+', 평범한 생활','category':'기타'}
