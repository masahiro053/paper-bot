# ==========================================
# config.py: 設定ファイル
# ==========================================

## 【大カテゴリ】対象とするドメイン・テーマ（いずれかを含む）
# 【大カテゴリ】ドメインを明確に絞る
MAJOR_KEYWORDS = [
    # --- マーケティング・広告 ---
    "Advertising",
    "Marketing",
    "Ad Tech",
    "Marketing Mix Modeling",
    # --- AIO / GEO ---
    "Generative Engine Optimization",
    "Generative Search",
    "AI Search",
    # --- エージェント業務自動化（広すぎる "Multi-Agent" 単体は削除） ---
    "LLM Agent",
    "Agentic Workflow",
    "Workflow Automation",
    "Human-AI Collaboration",
]

# 【小カテゴリ】実務・実装に直結する技術へ絞る（広すぎる "Evaluation", "Brand" を削除）
MINOR_KEYWORDS = [
    # --- マーケ・因果推論 ---
    "Causal Inference",
    "Uplift Modeling",
    "Attribution",
    # --- エージェント実装・AIO ---
    "Tool Use",
    "Agent Memory",
    "Orchestration",
    "Computer Use",
    "RAG",
    "Citation",
]

# 【除外カテゴリ】ノイズを弾くキーワード（これらを含む論文は除外）
EXCLUDE_KEYWORDS = [
    # --- 金融・トレーディング系 ---
    "Financial",
    "Finance",
    "Stock Market",
    "Trading",
    "Portfolio",
    "Cryptocurrency",
    "Market Maker",
    "Asset Pricing",
    # --- 過去ログで混入した他分野ノイズ ---
    "Electricity",       # 電力負荷予測など
    "Power Grid",
    "Clinical",          # 医療・臨床系
    "Medical",
    "Patient",
    "Autonomous Driving", # 自動運転・物理ロボット系
    "Robotics",
]

# 取得する論文の数（スマホで毎朝サクッと読むなら3〜5件がおすすめです）
NUM_PAPERS = 5

# Geminiによる要約生成用のプロンプトテンプレート
PROMPT_TEMPLATE = """
あなたはデータマーケティングおよびAIエージェント技術に精通したリサーチャーです。
以下の論文を要約してください。無理に特定の業務へこじつけず、論文本来の価値が伝わるように出力してください。

【タイトル】: {title}
【アブストラクト】: {abstract}

出力形式:
■ カテゴリ判定: [AIエージェント / AIO・検索 / マーケティング・因果推論 / その他AI技術] から最も近いものを1つ選択
■ 一言でいうと: （50字以内で本質を要約）
■ 核心となる手法・発見:
・（箇条書き3点、専門用語は噛み砕く）
■ 実務への示唆:
・エージェント設計、AIO、マーケティング分析のいずれかに直接活かせる場合のみ具体的に記載。直接関係が薄い場合は「技術トレンドとしての注目点」を1行で簡潔に記載。
"""

# ==========================================
# 💡 追加：過去に取得した論文IDを保存するファイル名
# ==========================================
HISTORY_FILE = "history.txt"