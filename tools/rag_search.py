
from pathlib import Path
import re

# 프로젝트 폴더 경로
BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_DIR = BASE_DIR / "documents"


def load_documents():
    """RAG 문서 2개를 불러오는 함수"""

    documents = []

    file_names = [
        "emotion_guide.md",
        "message_guide.md"
    ]

    for file_name in file_names:
        file_path = DOCUMENT_DIR / file_name

        if not file_path.exists():
            continue

        content = file_path.read_text(encoding="utf-8")

        # Markdown의 제목(##)을 기준으로 문서 나누기
        sections = re.split(r"(?=^## )", content, flags=re.MULTILINE)

        for section in sections:
            section = section.strip()

            if section:
                documents.append({
                    "source": file_name,
                    "content": section
                })

    return documents


def search_rag(query, emotion=""):
    """검색어와 감정을 이용해 관련 문서 검색"""

    documents = load_documents()

    if not documents:
        return []

    search_text = f"{query} {emotion}".lower()

    # 검색어를 단어 단위로 분리
    keywords = [
        word for word in re.findall(r"[가-힣a-zA-Z0-9]+", search_text)
        if len(word) >= 2
    ]

    results = []

    for document in documents:
        content = document["content"].lower()

        score = 0

        for keyword in keywords:
            if keyword in content:
                score += 1

        if score > 0:
            results.append({
                "source": document["source"],
                "content": document["content"],
                "score": score
            })

    # 관련성이 높은 문서를 먼저 표시
    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:3]

# 기존 문서 로더를 유지하고 파일별 검색 및 출처 항목을 추가한다.
def search_rag(query, filename=None, limit=3):
    words=re.findall(r'[가-힣a-zA-Z0-9]+',str(query).lower())
    candidates=[]
    for doc in load_documents():
        if filename and doc['source']!=filename: continue
        body=doc['content']; heading=body.splitlines()[0]
        score=sum(w in body.lower() for w in words if len(w)>=2)
        if score<=0: continue
        candidates.append(dict(source=doc['source']+' · '+heading,text=body,score=score))
    return sorted(candidates,key=lambda r:r['score'],reverse=True)[:limit]
