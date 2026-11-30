import os
import time
import requests
import random
import xml.etree.ElementTree as ET
from google import genai
import config

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
LINE_USER_ID = os.getenv('LINE_USER_ID')

def load_history(filepath):
    """過去の送信済み論文IDリストを読み込む"""
    if not os.path.exists(filepath):
        return set()
    with open(filepath, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f if line.strip())

def save_history(filepath, new_ids):
    """新しく送信した論文IDを履歴ファイルに追記する"""
    with open(filepath, "a", encoding="utf-8") as f:
        for paper_id in new_ids:
            f.write(f"{paper_id}\n")

def build_arxiv_query(major_kws, minor_kws, exclude_kws=None):
    major_query = "(" + " OR ".join([f'all:"{k}"' for k in major_kws]) + ")"
    minor_query = "(" + " OR ".join([f'all:"{k}"' for k in minor_kws]) + ")"
    query = f"{major_query} AND {minor_query}"

    if exclude_kws:
        exclude_terms = [f'all:"{k}"' for k in exclude_kws]
        exclude_terms.extend(['cat:q-fin.*', 'cat:cs.RO'])  # 金融・ロボティクス分野を丸ごと除外
        exclude_query = "(" + " OR ".join(exclude_terms) + ")"
        query = f"({query}) ANDNOT {exclude_query}"

    return query

def fetch_arxiv_papers(query, fetch_count=100):
    """指定した件数の論文データを取得する"""
    url = "https://export.arxiv.org/api/query"
    params = {
        "search_query": query,
        "start": 0,　# 変更後（確実に最新から順にチェックする）
        "max_results": fetch_count,
        "sortBy": "submittedDate",
        "sortOrder": "descending"
    }
    headers = {"User-Agent": "DailyArxivBot/1.0"}
    
    # 💡 arXivの重い処理にも耐えられるよう timeout=60 に設定
    response = requests.get(url, params=params, headers=headers, timeout=60)
    response.raise_for_status()
    
    root = ET.fromstring(response.text)
    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    
    papers = []
    for entry in root.findall('atom:entry', ns):
        papers.append({
            'title': entry.find('atom:title', ns).text.replace('\n', ' ').strip(),
            'abstract': entry.find('atom:summary', ns).text.replace('\n', ' ').strip(),
            'year': entry.find('atom:published', ns).text[:10],
            'id': entry.find('atom:id', ns).text
        })
    return papers

def summarize_paper(paper_data, client):
    prompt = config.PROMPT_TEMPLATE.format(
        title=paper_data['title'],
        abstract=paper_data['abstract']
    )
    # 💡 新しいGenAI SDKとの互換性を確保するため、gemini-2.5-flash を指定
    response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
    return response.text

def send_to_line(message):
    url = "https://api.line.me/v2/bot/message/push"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}"
    }
    payload = {
        "to": LINE_USER_ID,
        "messages": [{"type": "text", "text": message}]
    }
    response = requests.post(url, headers=headers, json=payload, timeout=15)
    response.raise_for_status()

def main():
    if not all([GEMINI_API_KEY, LINE_CHANNEL_ACCESS_TOKEN, LINE_USER_ID]):
        print("環境変数が設定されていません。")
        return
        
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    # 1. 履歴の読み込み
    history_ids = load_history(config.HISTORY_FILE)
    
    # 2. 論文を多め（100件）に取得
    query = build_arxiv_query(config.MAJOR_KEYWORDS, config.MINOR_KEYWORDS)
    
    # 💡 arXiv APIのエラーをキャッチして綺麗に終了させる
    try:
        papers = fetch_arxiv_papers(query, fetch_count=100)
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            print("⚠️ arXiv APIの利用制限（429 Too Many Requests）に達しました。しばらく時間をおいてから再実行してください。")
        else:
            print(f"⚠️ arXiv APIで通信エラーが発生しました: {e}")
        return
    except Exception as e:
        print(f"⚠️ arXivからの論文取得中に予期せぬエラーが発生しました: {e}")
        return
        
    # 💡 変数をしっかり定義
    new_papers_count = 0
    new_sent_ids = []
    
    # 3. 取得した論文を1件ずつチェック
    for paper in papers:
        # すでに送信済みの論文はスキップ
        if paper['id'] in history_ids:
            continue
            
        # 💡 Gemini APIのエラーをキャッチしてスキップさせる
        try:
            summary = summarize_paper(paper, client)
        except Exception as e:
            print(f"⚠️ 論文 '{paper['title']}' の要約中にAPIエラーが発生したためスキップします: {e}")
            time.sleep(15) # エラー時もAPI制限回避のために休む
            continue
        
        msg = (f"📚 論文速報 ({new_papers_count+1}/{config.NUM_PAPERS})\n━━━━━━━━━━━━\n"
               f"💡 {paper['title']}\n📅 {paper['year']}\n━━━━━━━━━━━━\n\n"
               f"{summary}\n\n🔗 原文リンク\n{paper['id']}")
               
        send_to_line(msg)
        
        new_sent_ids.append(paper['id'])
        new_papers_count += 1
        
        # 目標件数（3件）に達したらループを抜ける
        if new_papers_count >= config.NUM_PAPERS:
            break
            
        # 💡 Geminiの無料枠制限（1分間に5回）を超えないよう15秒休む
        time.sleep(15)
        
    # 4. 新しく送った論文があれば、履歴ファイルに追記して保存
    if new_sent_ids:
        save_history(config.HISTORY_FILE, new_sent_ids)
        print(f"{len(new_sent_ids)}件の新規論文を送信し、履歴を更新しました。")
    else:
        print("新しい論文はありませんでした。")

if __name__ == "__main__":
    main()