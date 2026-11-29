"""UchUchU グローバル設定。

サイト全体のメタ情報・データソース・言語設定を一元管理する。
運用中に外部AI APIを一切叩かない設計（収集はすべて無料の公開API/RSS）。
"""
from __future__ import annotations

import os
from pathlib import Path

# --- パス ---------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CONTENT_DIR = ROOT / "content"
ARTICLES_DIR = CONTENT_DIR / "articles"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
STATIC_DIR = ROOT / "static"
DIST_DIR = ROOT / "dist"

# --- サイト情報 ---------------------------------------------------------
SITE_NAME = "UchUchU"
SITE_TAGLINE = {
    "ja": "宇宙産業と、日本のものづくりをつなぐ。",
    "en": "Connecting Japan's manufacturing to the space industry.",
}
SITE_DESCRIPTION = {
    "ja": "日本の製造業が宇宙産業に参入・受注するための実務メディア。"
          "宇宙関連企業データベース、参入ガイド、調達情報、国内外のニュースを集約。",
    "en": "A practical media for manufacturers entering the space supply chain — "
          "company database, entry guides, procurement information, and global news.",
}
# 独自ドメイン。dist/CNAME に書き出され、GitHub Pages がこのドメインで配信する。
# 空文字にすると CNAME を出力しない（github.io のURLで公開）。
SITE_DOMAIN = "uchuchu.tech"

# 公開URL。デプロイ時に環境変数 SITE_BASE_URL で上書き可。
SITE_BASE_URL = "https://uchuchu.tech"

# --- 問い合わせ ---------------------------------------------------------
# 静的サイトのためサーバー側フォーム処理を持てない。
# mailto: で件名・本文を事前入力し、送信の手間を最小化する。
# 問い合わせはフォーム(GAS)で受けるため、サイト上にアドレスを出さない。
# 出すとスパム収集ボットに拾われ、迷惑メールが増える。
# 内部処理でも使わない（宛先はGAS側の NOTIFY_TO で管理する）。
CONTACT_EMAIL = ""

# Googleフォームの埋め込みURL。
# 設定すると問い合わせページにフォームを埋め込む。
# 空のあいだは、メーラーを開く自前フォームにフォールバックする。
# 取得方法: Googleフォーム編集画面 → 送信 → < > タブ → src="..." の中身
GOOGLE_FORM_URL = ""

# フォーム送信先。FormSubmit を使うと、アカウント登録もAPIキーも不要で
# 静的サイトのままフォーム送信を受け取れる。
# 初回送信時に CONTACT_EMAIL 宛へ有効化リンクが届き、一度クリックすれば以降は直接届く。
# 空にすると mailto フォールバック（訪問者のメーラーが開く）に戻る。
# メディア事業部 共通GAS（全メディアの問い合わせを1つのデプロイで受ける）。
# 第三者サービスを経由せず、自社のGoogleアカウント内で完結する。
# 実体: claude_AIR/TOEcompany/メディア事業部/共通/gas/受付.gs
FORM_ENDPOINT = "https://script.google.com/macros/s/AKfycbxqiGT4qGvWQf7Ip3IQyVLLSf8cfpBdl6ehGaIKucg8H0aMmywALYG24J0s58LneeBx/exec"
GOOGLE_FORM_HEIGHT = 1200
COMPANY_NAME = "株式会社TOE"
COMPANY_URL = "https://gtoe.info/"

# 運営会社ページに載せる情報。
# メディアの信頼性（E-E-A-T）は「誰が運営しているか」が明確なほど高く評価される。
# 連絡先は載せない — 問い合わせはフォームで受けるため。
COMPANY_PROFILE = [
    ("社号", "株式会社TOE（ティーオーイー）"),
    ("代表取締役社長", "小嶋 譲司"),
    # 2026-11-12ごろ移転（HAKATA LAB）。旧: 中央区渡辺通1丁目9-3 1丁目ビル203号
    ("福岡本社", "〒812-0012 福岡県福岡市博多区博多駅中央街5-3 2階（HAKATA LAB）"),
    ("東京オフィス", "〒114-0001 東京都北区東十条1丁目12-7 303号"),
    ("大阪出張所", "〒537-0012 大阪市東成区大今里2丁目9-5-615"),
    ("事業内容", "Web制作／AI開発"),
    ("公式サイト", "https://gtoe.info/"),
]

# --- アクセス解析 -------------------------------------------------------
# GA4 の測定ID（G-XXXXXXXXXX）。空のあいだはタグを一切出力しない。
# メディアごとに変わるためテンプレートに直書きせず、ここだけを差し替える。
# 環境変数 UCHUCHU_GA_ID でも上書きできる（本番だけ計測したい場合に使う）。
GA_MEASUREMENT_ID = os.environ.get("UCHUCHU_GA_ID", "G-N2EDF9P7P6")

LANGS = ["ja", "en"]
DEFAULT_LANG = "ja"

# --- データソース -------------------------------------------------------
# RSSニュースソース。lang でどちらの言語版に載せるかを決める。
# 個別ソースが落ちても収集全体は継続する（フェイルソフト）。
#
# "topic_filter": True を付けたソースは宇宙以外の記事も配信するため、
# 宇宙関連キーワードに一致した記事だけを採用する（sources.py の is_space_related）。
NEWS_SOURCES = [
    # --- 日本語ソース（一次情報・専門メディア）---
    # 日本語サイトが主軸のため、日本語オリジナル記事の比率を重視する。
    {"id": "jaxa", "name": "JAXA", "lang": "ja",
     "url": "https://www.jaxa.jp/rss/press_j.rdf", "type": "rss"},
    {"id": "naoj", "name": "国立天文台", "lang": "ja",
     "url": "https://www.nao.ac.jp/atom.xml", "type": "rss", "topic_filter": True},
    {"id": "sorae", "name": "sorae", "lang": "ja",
     "url": "https://sorae.info/feed", "type": "rss"},
    {"id": "spacemedia", "name": "Space Media", "lang": "ja",
     "url": "https://spacemedia.jp/feed", "type": "rss"},
    {"id": "sorabatake", "name": "宙畑", "lang": "ja",
     "url": "https://sorabatake.jp/feed/", "type": "rss"},
    {"id": "astroarts", "name": "アストロアーツ", "lang": "ja",
     "url": "https://www.astroarts.co.jp/article/feed.atom", "type": "rss"},
    # 総合メディア（宇宙関連記事のみ採用）
    {"id": "wired_jp", "name": "WIRED.jp", "lang": "ja",
     "url": "https://wired.jp/feed/rss", "type": "rss", "topic_filter": True},
    {"id": "gizmodo_jp", "name": "ギズモード・ジャパン", "lang": "ja",
     "url": "https://www.gizmodo.jp/index.xml", "type": "rss", "topic_filter": True},
    {"id": "karapaia", "name": "カラパイア", "lang": "ja",
     "url": "https://karapaia.com/index.rdf", "type": "rss", "topic_filter": True},

    # --- 英語ソース（公式機関）---
    {"id": "nasa", "name": "NASA", "lang": "en",
     "url": "https://www.nasa.gov/news-release/feed/", "type": "rss"},
    {"id": "esa", "name": "ESA", "lang": "en",
     "url": "https://www.esa.int/rssfeed/Our_Activities/Space_News", "type": "rss"},
    {"id": "esa_science", "name": "ESA Science", "lang": "en",
     "url": "https://www.esa.int/rssfeed/Our_Activities/Space_Science", "type": "rss"},

    # --- 英語ソース（専門メディア）---
    {"id": "spacenews", "name": "SpaceNews", "lang": "en",
     "url": "https://spacenews.com/feed/", "type": "rss"},
    {"id": "spaceflightnow", "name": "Spaceflight Now", "lang": "en",
     "url": "https://spaceflightnow.com/feed/", "type": "rss"},
    {"id": "nasaspaceflight", "name": "NASASpaceflight", "lang": "en",
     "url": "https://www.nasaspaceflight.com/feed/", "type": "rss"},
    {"id": "payloadspace", "name": "Payload", "lang": "en",
     "url": "https://payloadspace.com/feed/", "type": "rss"},
    {"id": "everydayastronaut", "name": "Everyday Astronaut", "lang": "en",
     "url": "https://everydayastronaut.com/feed/", "type": "rss"},
    {"id": "space_com", "name": "Space.com", "lang": "en",
     "url": "https://www.space.com/feeds/all", "type": "rss"},
    {"id": "universetoday", "name": "Universe Today", "lang": "en",
     "url": "https://www.universetoday.com/feed", "type": "rss"},
    {"id": "arstechnica", "name": "Ars Technica", "lang": "en",
     "url": "https://arstechnica.com/science/space/feed/", "type": "rss"},
    {"id": "phys_space", "name": "Phys.org", "lang": "en",
     "url": "https://phys.org/rss-feed/space-news/", "type": "rss"},
    {"id": "skyandtelescope", "name": "Sky & Telescope", "lang": "en",
     "url": "https://skyandtelescope.org/feed/", "type": "rss", "topic_filter": True},
    {"id": "teslarati", "name": "Teslarati", "lang": "en",
     "url": "https://www.teslarati.com/feed/", "type": "rss", "topic_filter": True},

    # --- 英語ソース（API・ページング対応）---
    {"id": "spaceflightnews", "name": "Spaceflight News", "lang": "en",
     "url": "https://api.spaceflightnewsapi.net/v4/articles/", "type": "spaceflightnews",
     "pages": 6, "per_page": 50},
]

# 打ち上げ（Launch Library 2 / The Space Devs）— 無料・言語非依存
# 予定と実績の両方を集め、打ち上げページの厚みを出す。
LAUNCH_UPCOMING_URL = "https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=100&mode=detailed"
LAUNCH_PREVIOUS_URL = "https://ll.thespacedevs.com/2.2.0/launch/previous/?limit=100&mode=detailed"

# 論文（arXiv）— 宇宙開発関連カテゴリを拡張
ARXIV_QUERY_URL = (
    "http://export.arxiv.org/api/query?"
    "search_query=cat:astro-ph.IM+OR+cat:astro-ph.EP+OR+cat:physics.space-ph"
    "+OR+cat:astro-ph.SR+OR+cat:astro-ph.GA+OR+cat:astro-ph.HE"
    "&sortBy=submittedDate&sortOrder=descending&max_results=350"
)

# 調達情報（官公需情報ポータルサイト / 中小企業庁）— 無料の公開API
#
# 読者を「宇宙産業に参入したい製造業」と「サプライヤーを探す宇宙ベンチャー」に
# 絞ったとき、その両者が毎日確認する実務情報がこれ。ニュースは他媒体でも
# 読めるが、宇宙分野の調達だけを集めた一覧はどこにもない。
PROCUREMENT_API = "https://www.kkj.go.jp/api/"
# このサーバは誤った中間証明書を送るため、標準のCA束では検証に失敗する
# （macOSのcurlは中間を自動取得するので通るが、Pythonは通らない）。
# 検証を切らず、正しい中間とルートを同梱して通す。
KKJ_CA_BUNDLE = Path(__file__).resolve().parent / "certs" / "kkj-chain.pem"
# 複数の語で引いて重複排除する。1語だけでは取りこぼす（機関名では
# 案件名に宇宙と入らないものが拾えず、語だけでは他省庁の誤ヒットが増える）。
PROCUREMENT_QUERIES = [
    "宇宙航空研究開発機構", "人工衛星", "ロケット", "宇宙機", "宇宙開発",
]
# 案件名がこの語を含むものだけ残す。
# 概要まで見ると、造林事業や下水道工事の定型文にある「観測」「軌道」で
# 誤ヒットして一覧が使い物にならなくなる（実測で368件中9割が無関係だった）。
# 判定は案件名に限り、語も宇宙分野に固有のものだけに絞る。
PROCUREMENT_KEYWORDS = (
    "宇宙", "衛星", "ロケット", "打上", "打ち上げ", "探査機", "宇宙機",
    "JAXA", "軌道上", "深宇宙", "無重力", "微小重力",
)
# 宇宙分野の発注機関。案件名に語が無くても、ここからの発注は残す。
PROCUREMENT_ORGS = ("宇宙航空研究開発機構", "情報通信研究機構")
PROCUREMENT_LIMIT = 150

# --- Google にだけ見せないページ（2026-11-28）---------------------------
# 実測（2026-11-28）: 全31,308ページのうち自社の記事は0.4%。論文の抄録（英語の写し）
# 17,090ページ・ニュースの一覧・トピックの一覧・ページ送りが Google から見えていて、
# 自作の記事123本・打ち上げ82ページは Google の登録0だった（URL検査の全数）。
# 「中身の無いページを大量に持つサイト」と評価され、良いページまで読みに来ない。
#
# ページは消さない（Bing は論文ページで検索流入があるため）。googlebot 名の noindex で
# Google にだけ見せず、sitemap.xml（Google 向け）からも外す。Bing 向けには
# sitemap-bing.xml に従来どおりの一覧を出し、IndexNow もそちらを送る。
# 戻すときはこのタプルを空にする。
GOOGLE_NOINDEX_PREFIXES = ("p/", "papers/", "news/", "topics/", "search/")
# 2026-11-29 新サイト UCHU（https://uchu.monster）の公開に合わせ、このサイトは全ページを
# Google にだけ見せない（小嶋さん「新ドメインの方が早い」→作り直し）。Bing と ChatGPT 経由の
# 読者のために、サイトは閉じず Bing 向けには今までどおり出す。リダイレクトはしない
# （中身の薄い旧サイトの評価を新サイトに持ち込まないため）。戻すときは False に。
GOOGLE_NOINDEX_ALL = True
NEW_SITE_URL = "https://uchu.monster/"
# 毎日の「○○は製造業に何を意味するか」記事（slug が news-YYYY-MM-DD）。
# 115本中105本が同じ型で、題材が宇宙の仕事と関係ない日もあった。
GOOGLE_NOINDEX_ARTICLE_SLUG_PREFIX = "news-"
# 一覧の2ページ目以降（news/2/ など）も Google には見せない。
GOOGLE_NOINDEX_PAGINATION = True

# 保持する最大件数（アーカイブ蓄積の上限）
#
# 2026-08-25: 600 / 350 は「上限」ではなく「削除装置」として働いていた。
# 収集元を増やしてニュースが1日50〜78件入るようになった結果、600件の枠は
# 11日分しか持たず、毎日およそ50〜70本の公開済みページが data から消え、
# サイト上で 404 になっていた。Google が7月に登録したページはほぼ全滅し、
# 8/18 から検索の表示が 41→4/日 に落ちた。Bing は落ちていないので
# 検索エンジン側の問題ではなく、これが原因。
#
# 一度公開したURLは消さない。増える分は一覧のページ送りが吸収する。
# 枠は「無制限にしない」ための安全弁として残すが、実データより十分大きく取る。
NEWS_LIMIT = 30000
PAPERS_LIMIT = 20000
LAUNCHES_LIMIT = 200

# 一覧ページの1ページあたり表示件数
PAGE_SIZE = 30

# ネットワーク
HTTP_TIMEOUT = 25
USER_AGENT = "UchUchU/1.0 (+https://github.com/; space-news aggregator)"
