import subprocess, time, sys, os

BOT_SCRIPT = os.path.join(os.path.dirname(__file__), "telegram_bot.py")
VENV_PY = os.path.join(os.path.dirname(__file__), "..", "mem0-venv", "Scripts", "python.exe")

def start_bot():
    return subprocess.Popen([VENV_PY, BOT_SCRIPT], cwd=os.path.dirname(BOT_SCRIPT))

print("Watchdog: starting bot...")
proc = start_bot()
time.sleep(3)

while True:
    if proc.poll() is not None:
        code = proc.returncode
        print(f"Watchdog: bot exited (code {code}), restarting in 5s...")
        time.sleep(5)
        proc = start_bot()
        time.sleep(3)
    else:
        time.sleep(5)
