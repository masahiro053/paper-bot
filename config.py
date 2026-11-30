# ==========================================
# config.py: 設定ファイル
# ==========================================

## 【大カテゴリ】対象とするドメイン・テーマ（いずれかを含む）
MAJOR_KEYWORDS = [
    # --- 既存：マーケティング・広告 ---
    "Advertising",
    "Marketing",
    "Ad Tech",
    "Marketing Mix Modeling",
    # --- 新規：AIO / GEO（生成AI検索最適化） ---
    "Generative Engine Optimization",
    "Generative Search",
    "AI Search",
    "Search Engine Optimization",
    # --- 新規：GenTeam系（AIエージェントによる業務・協働） ---
    "LLM Agent",
    "AI Agent",
    "Multi-Agent",
    "Agentic Workflow",
    "Human-AI Collaboration",
    "Workflow Automation",
]

# 【小カテゴリ】具体的な技術・メカニズム（いずれかを含む）
MINOR_KEYWORDS = [
    # --- 既存：データサイエンス・因果推論 ---
    "Causal Inference",
    "Uplift Modeling",
    "Attribution",
    "Bayesian",
    "State Space Models",
    # --- 強化：エージェント実装・AIOの裏側 ---
    "Tool Use",
    "Agent Memory",
    "Orchestration",
    "Computer Use",
    "RAG",
    "Retrieval-Augmented Generation",
    "Citation",          # AIOの核心（引用・参照メカニズム）
    "Brand",             # LLM内のブランド推薦・言及分析
    "Evaluation",        # エージェントの業務評価・ベンチマーク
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
あなたはAIエージェント活用とデータマーケティングに精通したリサーチャーです。
以下の論文を、①業務自動化（マルチエージェント設計・ワークフロー効率化）または ②AIO/マーケティング施策 の観点で要約してください。

【タイトル】: {title}
【アブストラクト】: {abstract}

出力形式:
■ 一言でいうと（50字以内）
■ 核心となる手法・発見（箇条書き3点）
■ 実務への応用ヒント（エージェント設計やAIO施策にどう活かせるか）
"""

# ==========================================
# 💡 追加：過去に取得した論文IDを保存するファイル名
# ==========================================
HISTORY_FILE = "history.txt"