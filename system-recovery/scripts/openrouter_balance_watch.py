#!/usr/bin/env python3
"""OpenRouter balance watcher — เตือนเมื่อยอดคงเหลือต่ำกว่าเกณฑ์ (พร 10 ธ.ค. 2026: เกณฑ์ $2).

no_agent cron job — เงียบ (ไม่มี output) เมื่อยอดยังเหลือมาก
พิมพ์ข้อความเตือนเฉพาะตอนยอด < LIMIT ครั้งแรก (hysteresis: ย้อนกลับมาที่ >= LIMIT+0.5 เพื่อ re-arm)
"""
import json, os, re, sys, urllib.request

LIMIT = 2.0
REARM = 2.5
STATE = os.path.expanduser("~/.hermes/scripts/openrouter_balance.state.json")


def get_key():
    for p in (os.path.expanduser("~/.hermes/.env"),):
        if os.path.exists(p):
            m = re.search(r'OPENROUTER_API_KEY\s*=\s*["\']?(sk-or-[^\s"\']+)', open(p, encoding="utf-8", errors="ignore").read())
            if m:
                return m.group(1)
    return None


def main():
    key = get_key()
    if not key:
        print("openrouter-balance: ไม่เจอ OPENROUTER_API_KEY ใน ~/.hermes/.env")
        sys.exit(1)
    try:
        req = urllib.request.Request("https://openrouter.ai/api/v1/credits",
                                     headers={"Authorization": f"Bearer {key}"})
        d = json.load(urllib.request.urlopen(req, timeout=30))["data"]
    except Exception as e:
        print(f"openrouter-balance: query fail: {e}")
        sys.exit(1)

    bal = d["total_credits"] - d["total_usage"]
    st = {"alerted": False}
    if os.path.exists(STATE):
        try:
            st = json.load(open(STATE))
        except Exception:
            pass

    if bal < LIMIT and not st.get("alerted"):
        st["alerted"] = True
        json.dump(st, open(STATE, "w"))
        print(f"⚠️ OpenRouter credit เหลือ ${bal:.2f} (ต่ำกว่า ${LIMIT:.0f}) — เติมเงินเข้า openrouter.ai/keys ได้แล้ว "
              f"(ใช้ไปแล้ว ${d['total_usage']:.2f} จาก ${d['total_credits']:.2f})")
    elif bal >= REARM and st.get("alerted"):
        st["alerted"] = False
        json.dump(st, open(STATE, "w"))
        # เงียบ — re-arm เรียบร้อย
    # else: เงียบ


if __name__ == "__main__":
    main()
