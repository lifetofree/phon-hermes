#!/usr/bin/env python3
"""Sync cron jobs + ops scripts → repo (กติกา owner 19 ธ.ค.: ย้ายเครื่องได้ทันที)
- ~/.hermes/cron/jobs.json → system-recovery/cron/jobs.json (สแกน secret ก่อน commit)
- ~/.hermes/scripts/*.{py,sh} → system-recovery/scripts/
- ~/scripts/*.sh (home scripts เช่น llama-clear-slots.sh) → system-recovery/scripts/home-scripts/
- commit+push เมื่อมี diff (เงียบเมื่อไม่มีอะไรเปลี่ยน)
"""
import glob, hashlib, json, os, re, shutil, subprocess, sys

HOME = os.path.expanduser("~")
REPO = f"{HOME}/hermes-agent"
DEST_SCRIPTS = f"{REPO}/system-recovery/scripts"
DEST_CRON = f"{REPO}/system-recovery/cron"
DEST_HOME_SH = f"{REPO}/system-recovery/scripts/home-scripts"
SECRET_PATTERNS = [r"ntn_[A-Za-z0-9]+", r"sk-[A-Za-z0-9\-_]{20,}", r"xox[baprs]-[A-Za-z0-9\-]+",
                   r"Bearer\s+[A-Za-z0-9\-_\.]{25,}", r"ghp_[A-Za-z0-9]{30,}"]


def sha(b):
    return hashlib.sha256(b).hexdigest()[:12]


def git(*args, cwd=REPO):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=120)


def main():
    changed = []
    os.makedirs(DEST_CRON, exist_ok=True)
    os.makedirs(DEST_HOME_SH, exist_ok=True)

    # 1) cron jobs
    src = f"{HOME}/.hermes/cron/jobs.json"
    if os.path.exists(src):
        data = open(src, "rb").read()
        hits = [p for p in SECRET_PATTERNS if re.search(p.encode() if False else p, data.decode("utf-8", "ignore"))]
        if hits:
            print(f"⚠️ jobs.json มี pattern คล้าย secret: {hits} — ยังไม่ commit (ตรวจก่อน)")
            sys.exit(1)
        dst = f"{DEST_CRON}/jobs.json"
        if not os.path.exists(dst) or sha(open(dst, "rb").read()) != sha(data):
            open(dst, "wb").write(data)
            changed.append("cron/jobs.json")

    # 2) hermes scripts
    for f in glob.glob(f"{HOME}/.hermes/scripts/*.py") + glob.glob(f"{HOME}/.hermes/scripts/*.sh"):
        dst = f"{DEST_SCRIPTS}/{os.path.basename(f)}"
        data = open(f, "rb").read()
        if not os.path.exists(dst) or sha(open(dst, "rb").read()) != sha(data):
            open(dst, "wb").write(data)
            changed.append(f"scripts/{os.path.basename(f)}")

    # 3) home scripts (.sh)
    for f in glob.glob(f"{HOME}/scripts/*.sh"):
        dst = f"{DEST_HOME_SH}/{os.path.basename(f)}"
        data = open(f, "rb").read()
        if not os.path.exists(dst) or sha(open(dst, "rb").read()) != sha(data):
            open(dst, "wb").write(data)
            changed.append(f"home-scripts/{os.path.basename(f)}")

    # 3.5) systemd user units (เผื่อย้ายเครื่อง — ไม่มี secret)
    DEST_SYSTEMD = f"{REPO}/system-recovery/systemd"
    os.makedirs(DEST_SYSTEMD, exist_ok=True)
    for f in glob.glob(f"{HOME}/.config/systemd/user/*.service") + glob.glob(f"{HOME}/.config/systemd/user/*.timer"):
        dst = f"{DEST_SYSTEMD}/{os.path.basename(f)}"
        data = open(f, "rb").read()
        hits = [p for p in SECRET_PATTERNS if re.search(p, data.decode("utf-8", "ignore"))]
        if hits:
            print(f"⚠️ {os.path.basename(f)} มี pattern คล้าย secret: {hits} — ข้าม")
            continue
        if not os.path.exists(dst) or sha(open(dst, "rb").read()) != sha(data):
            open(dst, "wb").write(data)
            changed.append(f"systemd/{os.path.basename(f)}")

    if not changed:
        sys.exit(0)
    git("add", "-A", "system-recovery")
    c = git("commit", "-m", "ops backup: " + ", ".join(changed[:8]) + ("…" if len(changed) > 8 else ""))
    if c.returncode == 0:
        p = git("push", "origin", "main")
        print(f"backup+push: {len(changed)} ไฟล์ ({', '.join(changed[:5])}{'…' if len(changed) > 5 else ''})" +
              ("" if p.returncode == 0 else f" | push FAIL: {p.stderr.strip()[:80]}"))
    else:
        print("commit fail:", c.stderr.strip()[:100]); sys.exit(1)


if __name__ == "__main__":
    main()
