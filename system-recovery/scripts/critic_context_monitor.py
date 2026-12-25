# -*- coding: utf-8 -*-
# critic_context_monitor.py — คุม context ของ Critic ด้วย protocol เดียวกับ AW (size trigger)
# ตรรกะ: session > SIZE_LIMIT → STOP_NOW → Critic เขียน handoff → archive → session ใหม่ทำงานต่อ
import json, os, time, subprocess, io, base64

CRITIC_AGENT = "agent-377d48cc-19ae-45bf-b29d-34c1c393f808"
SESSION_DIR = f"/data/.pi/agent/sessions/--data-OpenBot-Agents-{CRITIC_AGENT}--"
ARCHIVE_DIR = "/data/.pi/agent/sessions_archive"
SIZE_LIMIT = 8 * 1024 * 1024  # 8MB (deepseek ใช้ข้อความยาว — เผื่อ margin)
STATE = "/home/lifetofree/.hermes/cache/critic_ctx_monitor.state.json"
LOG = "/home/lifetofree/hermes-agent/critic-ctx-kills.log"

def sh(code, timeout=60):
    r = subprocess.run(["docker", "exec", "openbot-real-openbot-1", "python3", "-c", code],
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip()


def telegram_alert(msg):
    import urllib.request, urllib.parse, os as _os
    tok = None
    for line in io.open('/home/lifetofree/.hermes/.env', encoding='utf-8'):
        if line.startswith('TELEGRAM_BOT_TOKEN='):
            tok = line.split('=', 1)[1].strip().strip('"')
    if not tok:
        print("ไม่มี TELEGRAM_BOT_TOKEN — ข้าม alert"); return
    data = urllib.parse.urlencode({"chat_id": "8780418515", "text": msg}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data, timeout=15)
        print("alert ส่งแล้ว")
    except Exception as e:
        print("alert err:", str(e)[:80])

def biggest_session():
    code = (f"f=$(ls -S '{SESSION_DIR}'/*.jsonl 2>/dev/null | head -1); "
            f"if [ -n \"$f\" ]; then stat -c '%s %n' \"$f\"; else echo '0 none'; fi")
    out = sh(code)
    if not out.strip():
        return 0, ""
    parts = out.split(" ", 1)
    try:
        return int(parts[0]), parts[1] if len(parts) > 1 else ""
    except ValueError:
        return 0, ""

def write_stop_now():
    code = ("open('/data/outbox/STOP_NOW-CRITIC.md','w').write('''# STOP_NOW\n"
            "หยุดทันที เขียน handoff หนึ่งหน้า (ทำถึงไหน/เหลืออะไร/เริ่มตรงไหน) "
            "แล้วลบไฟล์นี้ทิ้งเอง จากนั้นรอ dispatch ถัดไปแล้วทำงานต่อจาก handoff''')\n"
            "print('written')")
    print("STOP_NOW:", sh(code))
        telegram_alert("🛑 STOP_NOW-CRITIC ยิงแล้ว: session เกิน 8MB — Critic กำลังเขียน handoff และจะกลับมาทำงานเองตาม protocol")

def do_reset(reason):
    ts = time.strftime("%Y%m%d-%H%M%S")
    code = (f"import shutil, os; os.makedirs('{ARCHIVE_DIR}', exist_ok=True); "
            f"shutil.move('{SESSION_DIR}', '{ARCHIVE_DIR}/{ts}-{CRITIC_AGENT}') "
            f"if os.path.isdir('{SESSION_DIR}') else print('no dir')")
    print("archive:", sh(code)[:80])
    st = json.load(open(STATE, encoding='utf-8'))
    st["last_reset"] = reason
    st["last_reset_ts"] = time.time()
    json.dump(st, open(STATE, 'w', encoding='utf-8'))
    with open(LOG, "a", encoding='utf-8') as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M UTC')} | 🔪 Critic reset: {reason}\n")

def main():
    if not os.path.exists(STATE):
        json.dump({}, open(STATE, 'w', encoding='utf-8'))
    size, path = biggest_session()
    mb = size // 1024 // 1024
    if size >= SIZE_LIMIT:
        write_stop_now()
        # รอให้ Critic consume + handoff (สูงสุด 6 นาที) แล้ว archive ให้เอง
        for i in range(12):
            time.sleep(30)
            gone = sh("ls /data/outbox/STOP_NOW-CRITIC.md 2>/dev/null && echo YES || echo NO") == "NO"
            if gone:
                break
        else:
            do_reset(f"forced — Critic ไม่ consume STOP_NOW ใน 6 นาที (size {mb}MB)")
            return
        do_reset(f"stop_pending [size {mb}MB ≥ 8MB] + Critic consume เอง")
    else:
        print(f"Critic session {mb}MB < 8MB — ปกติ")

if __name__ == "__main__":
    main()
