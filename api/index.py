import os,base64,json,io
from fastapi import FastAPI,HTTPException
from PIL import Image
from tools.image_analysis import analyze_image,ask
from tools.rag_search import search_rag
from tools.data_analysis import analyze_data
from tools.chart import generate_chart
from tools.agent import run_agent
app=FastAPI()
E=['행복','설렘','만족','평온','일상','피곤','쓸쓸함','슬픔','불안']; S=dict(zip(E,[5,4,4,3,3,2,2,1,1]))
@app.post('/api/index/analyze')
@app.post('/api/analyze')
def analyze(body:dict):
 try:
  photo=base64.b64decode(body['photo'].split(',')[1]); im=Image.open(io.BytesIO(photo)).convert('RGB'); im.thumbnail((1000,1000)); buf=io.BytesIO(); im.save(buf,format='JPEG'); photo=buf.getvalue()
  if not body.get('consent'): raise HTTPException(400,'사진 외부 전송 동의가 필요합니다.')
  if not os.getenv('GEMINI_API_KEY'): raise HTTPException(503,'Vercel에 GEMINI_API_KEY를 설정하세요.')
  return run_agent(str(body.get('goal','사진 분위기에 맞는 감정과 한 줄 문구 추천'))[:300],photo=photo)
 except HTTPException: raise
 except Exception as exc: raise HTTPException(502,'Gemini 분석 실패: '+(str(exc) if isinstance(exc,RuntimeError) else type(exc).__name__))

@app.post('/api/index/report')
@app.post('/api/report')
def report(body:dict):
 if not body:return {'empty':True}
 for d,r in body.items():
  if not isinstance(r,dict) or r.get('emotion') not in E or type(r.get('score')) is not int or not 1<=r['score']<=5 or not isinstance(r.get('category'),str): raise HTTPException(400,'기록 입력 오류')
 try:
  result=run_agent('기록의 감정 점수 통계와 분포 차트 분석. 수치에 근거해 설명하고 진단하지 말 것.',records=body)
  if not result.get('error'): return result
  logs=result.get('logs',[])+[result['error']]
 except Exception as exc:
  logs=['에이전트 오류: '+type(exc).__name__]
 try:
  df,s=analyze_data(body); logs.append('대체 경로: analyze_data 실행 완료')
  charts=[json.loads(f.to_json()) for f in generate_chart(df,s)]; logs.append('대체 경로: generate_chart 실행 완료')
  return dict(mean=float(s['mean']),std=float(s['std']),max=int(s['max']),min=int(s['min']),counts=len(df),ratio=s['ratio'].to_dict(),by_day=s['by_day'].to_dict(),by_month=s['by_month'].to_dict(),charts=charts,reason='Gemini 에이전트 실패로 수치 통계만 제공합니다. 심리 진단이 아닙니다.',logs=logs)
 except Exception as exc:
  return {'error':'통계 분석 오류: '+type(exc).__name__,'logs':logs}

from pathlib import Path
from fastapi.responses import HTMLResponse
@app.get("/", response_class=HTMLResponse)
def home():
 return (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
