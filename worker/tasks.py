from celery import Celery
import subprocess
import os

REDIS_URL = os.getenv("REDIS_URL")

celery = Celery(
    "tasks",
    broker=REDIS_URL,
    backend=REDIS_URL
)


def run_command(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout


@celery.task(name="tasks.run_scan")
def run_scan(target):

    results = {}

    # Subdomains
    subdomains = run_command(f"subfinder -d {target}")
    results["subdomains"] = subdomains

    # Nmap
    nmap = run_command(f"nmap -sC -sV -p- {target}")
    results["nmap"] = nmap

    # Gobuster
    gobuster = run_command(
        f"gobuster dir -u http://{target} -w /wordlists/common.txt -q"
    )
    results["directories"] = gobuster

    # OSINT
    whois = run_command(f"whois {target}")
    results["whois"] = whois

    # Enviar resultado a Telegram
    send_to_telegram(target, results)


def send_to_telegram(target, results):

    import requests

    token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("AUTHORIZED_CHAT")

    text = f"""
🎯 Target: {target}

📡 Subdomains:
{results['subdomains'][:1000]}

🛰 Nmap:
{results['nmap'][:1000]}

📂 Directories:
{results['directories'][:1000]}
"""

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    requests.post(url, data={
        "chat_id": chat_id,
        "text": text
    })
