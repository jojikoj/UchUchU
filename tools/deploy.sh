#!/bin/bash
# dist/ を gh-pages ブランチへ公開する。
#
# 以前は dist/ 内で git init して push していたが、親リポジトリと
# 状態が混ざって「push したのに反映されない」事故が起きた。
# ここでは毎回まっさらな一時リポジトリを作って確実に上書きする。
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$(pwd)

# 日次収集と記事生成は別ジョブで走る。両方が同じ dist/ を作り直すと
# トップが欠けたまま公開判定に進むため、ビルドから push までを直列化する。
if [ "${UCHUCHU_DEPLOY_LOCKED:-}" != "1" ]; then
  exec /usr/bin/lockf -k -t 3600 "$ROOT/.deploy.lock" \
    /usr/bin/env UCHUCHU_DEPLOY_LOCKED=1 /bin/bash "$ROOT/tools/deploy.sh" "$@"
fi

# 検査はビルドの後に回す。check_links は dist/ の中身も見るため、
# 先に走らせると前回の（＝これから作り直す）生成物を検査してしまい、
# 直したはずの不具合で毎回止まる（2026-08-16、a/ 欠落の残骸で1735件の誤検知）。
python3 -m uchuchu.build

# トップページの有無をここで見る。
# 2026-08-16〜18、dist にトップだけが無い状態のまま3日間 push され、
# uchuchu.tech のトップが404で公開され続けた。ビルドのログは「home」と
# 出ていたし、check_links もトップが無いと黙って素通りしていた。
# 出荷物の骨格は、作った直後に自分の目で確かめる。
for f in index.html en/index.html sitemap.xml feed.xml 404.html; do
  if [ ! -s "dist/$f" ]; then
    echo "❌ ビルド結果に dist/$f がありません。公開を中止します" >&2
    exit 1
  fi
done

python3 tools/check_links.py            # リンク切れがあればここで止める

TMP=$(mktemp -d)
# 後片付けの失敗は公開の成否ではないので、落とさず警告だけ出す（終了コードを汚さない）。
trap 'rm -rf "$TMP" || echo "⚠️ 一時ディレクトリを消せませんでした: $TMP" >&2' EXIT
cp -R dist/. "$TMP/"
cd "$TMP"
git init -q
# dist は1万数千ファイルあり、commit すると loose object が gc.auto の閾値(6700)を超える。
# すると git が裏で gc --auto を起動し、スクリプト終了時の rm -rf "$TMP" と競合して
# "Directory not empty" になり、EXIT トラップが非0で終わって日次が失敗扱いになっていた
# （2026-11-02 夜以降）。一時リポジトリでは gc も maintenance も不要なので止める。
git config gc.auto 0
git config maintenance.auto false
git add -A
git -c user.email=noreply@anthropic.com -c user.name=deploy \
    commit -q -m "deploy $(date +%F_%H%M)"

# コミットしたツリーにトップが入っているか。
# dist にあっても、コピーや add の段で落ちれば本番からは消える。
# 送る直前の実物で確かめる。
if ! git ls-files --error-unmatch index.html >/dev/null 2>&1; then
  echo "❌ 公開ツリーに index.html が入っていません。push を中止します" >&2
  exit 1
fi
# push の認証。
# cron 環境では osxkeychain（gitの既定 credential helper）が
# ロック状態だと読めず "could not read Username" で失敗する（6:40の実例）。
# gh CLI のトークンは最小環境でも読めるので、あればそれを使う。
# トークンは実行時に取得し、ファイルにもログにも残さない。
REPO="github.com/jojikoj/UchUchU.git"
push_repo() {
  local token
  if token=$(gh auth token 2>/dev/null) && [ -n "$token" ]; then
    # -c で helper を空にし、キーチェーンを一切触らせない
    git -c credential.helper= \
        push -q -f "https://x-access-token:${token}@${REPO}" HEAD:gh-pages
  else
    git push -q -f "https://${REPO}" HEAD:gh-pages   # フォールバック
  fi
}
# 一時的な認証・ネットワーク不調に備えて、間隔を広げながら再試行する。
# 2026-12-16 18:47〜18:51、Wi-Fi が約4分切れた。5秒後の再試行1回では
# 切断中に使い切り、ビルド済みなのに公開できず日次が失敗した。
# 待ち時間の合計は395秒。数分の回線断はここで吸収する。
PUSHED=0
for wait_sec in 0 5 30 60 120 180; do
  if [ "$wait_sec" -gt 0 ]; then
    echo "⚠️ push に失敗。${wait_sec}秒後に再試行します" >&2
    sleep "$wait_sec"
  fi
  if push_repo; then
    PUSHED=1
    break
  fi
done
if [ "$PUSHED" = "1" ]; then
  echo "✅ gh-pages へ push しました"
else
  echo "❌ push に失敗（次回の実行で再度 push されます）"
  exit 1
fi

cd "$ROOT"

# 公開できたか、外から見て確かめる。
# GitHub Pages の反映には少し間があるので、間隔をあけて数回見る。
# ここで落ちたら日次が失敗として通知するので、404のまま気づかれない事態にはならない。
check_live() {
  local code i
  for i in 1 2 3 4 5 6; do
    code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 https://uchuchu.tech/ || echo 000)
    [ "$code" = "200" ] && { echo "✅ 本番のトップページ 200 を確認"; return 0; }
    sleep 20
  done
  echo "❌ 公開後もトップページが HTTP ${code} です（https://uchuchu.tech/）" >&2
  return 1
}
LIVE_OK=0
check_live || LIVE_OK=1

python3 -m uchuchu.indexnow            # 検索エンジンへ更新通知

exit $LIVE_OK
