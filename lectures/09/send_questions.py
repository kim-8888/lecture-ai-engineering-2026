"""第9回 宿題（基礎）：questions.tsv の質問を open-quri の demo-api に 1 問ずつ送る

open-quri のフォルダで `pnpm dev` を動かしたまま、別のターミナルで実行します。
1 問ごとに新しいスレッドで送り、トレース（apps/demo-api/data/traces.jsonl）が
1 行増えたことを確かめます。増えなければ（429・503 など）60 秒待って送り直します。

    python3 send_questions.py questions.tsv
    python3 send_questions.py questions.tsv --only 3,7   # 一部だけ送り直す

標準ライブラリだけで動きます。
"""

import argparse
import json
import sys
import time
import urllib.request
import uuid
from pathlib import Path

API = "http://localhost:8001"
TRACE_FILE = Path("apps/demo-api/data/traces.jsonl")


def read_questions(path: Path) -> list[tuple[str, str]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        rows.append((cols[0], cols[2]))
    return rows


def course_slug() -> str:
    with urllib.request.urlopen(f"{API}/v1/users/me/courses", timeout=30) as res:
        courses = json.load(res)
    if not courses:
        sys.exit("コースが見つかりません。index.sqlite を置いたか確かめてください")
    return courses[0]["slug"]


def trace_lines() -> int:
    if not TRACE_FILE.exists():
        return 0
    return len(TRACE_FILE.read_text(encoding="utf-8").splitlines())


def send(question: str, slug: str) -> str:
    body = json.dumps(
        {
            "message": question,
            "request_token": str(uuid.uuid4()),
            "scope": {"type": "course", "course_slug": slug},
        }
    ).encode()
    req = urllib.request.Request(
        f"{API}/v1/chat", data=body, headers={"Content-Type": "application/json"}
    )
    finish = ""
    with urllib.request.urlopen(req, timeout=300) as res:
        for raw in res:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            event = json.loads(line[6:])
            if event.get("type") == "finish":
                finish = str(event.get("reason", ""))
    return finish


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("questions", type=Path)
    parser.add_argument("--only", default="", help="送る番号（カンマ区切り）")
    parser.add_argument("--wait", type=int, default=35, help="1 問ごとの待ち秒数")
    args = parser.parse_args()

    if not TRACE_FILE.parent.exists():
        sys.exit("open-quri のフォルダ（リポジトリ直下）で実行してください")
    only = {n.strip() for n in args.only.split(",") if n.strip()}
    slug = course_slug()
    print(f"コース: {slug}")

    for no, question in read_questions(args.questions):
        if only and no not in only:
            continue
        for attempt in range(1, 4):
            before = trace_lines()
            print(f"[{no}] 送信 {attempt} 回目: {question}", flush=True)
            try:
                finish = send(question, slug)
            except Exception as e:  # noqa: BLE001 ネットワークや 5xx でも次へ進む
                finish = f"error: {e}"
            for _ in range(10):  # トレースは会話の保存のあとに書かれるので、少し待つ
                if trace_lines() > before:
                    break
                time.sleep(1)
            if trace_lines() > before:
                print(f"[{no}] OK（トレース記録あり）", flush=True)
                break
            print(f"[{no}] トレースが増えませんでした（{finish}）。60 秒待って送り直します", flush=True)
            time.sleep(60)
        else:
            print(f"[{no}] 3 回とも失敗。あとで --only {no} で送り直してください", flush=True)
        time.sleep(args.wait)

    print(f"\n完了。{TRACE_FILE} を提出用にコピーしてください")


if __name__ == "__main__":
    main()
