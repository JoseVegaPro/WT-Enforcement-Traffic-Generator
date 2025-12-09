#!/usr/bin/env python3
import subprocess
import socket
import time
import os
import shutil
from datetime import datetime
import requests

HOME = os.path.expanduser("~")
START_FILE = os.path.join(HOME, ".net_test_start")
LOG_FILE = os.path.join(HOME, "net_test.log")

# ===================== CONFIG ======================
PING_HOSTS = ["8.8.8.8", "1.1.1.1", "9.9.9.9"]
SUBNET_BASE = "10.19.89"
PORT_SCAN_SUBNET = "10.19.89"
PAYLOAD_URL = "insert Payload URL"
INTERVAL_SECONDS = 1800     # Run every 30 minutes

# DNS queries at the **start** of each cycle
DNS_DOMAINS = [
    "insert your domain",
    "insert your domain",
    "insert your domain"
]
# ====================================================

def health_check():
    """Run a basic startup self-test to verify environment and connectivity."""
    log_prefix = "HEALTH"
    # We can't call log() yet because it's defined below, so we'll just print here
    print(f"[{log_prefix}] Starting health check...")

    # Check required binaries
    for cmd in ("ping", "nmap"):
        path = shutil.which(cmd)
        if path is None:
            print(f"[{log_prefix}] ERROR: '{cmd}' not found in PATH. Install it before running long term.")
        else:
            print(f"[{log_prefix}] OK: '{cmd}' found at {path}")

    # Check DNS resolution for one of the configured domains
    test_domain = DNS_DOMAINS[0] if DNS_DOMAINS else "google.com"
    try:
        socket.gethostbyname_ex(test_domain)
        print(f"[{log_prefix}] OK: DNS resolution works for {test_domain}")
    except Exception as e:
        print(f"[{log_prefix}] WARN: DNS resolution failed for {test_domain}: {e}")

    # Check webhook POST
    try:
        r = requests.post(PAYLOAD_URL, data=b"health_check")
        print(f"[{log_prefix}] OK: Webhook POST returned status {r.status_code}")
    except Exception as e:
        print(f"[{log_prefix}] WARN: Webhook POST failed: {e}")

    print(f"[{log_prefix}] Health check complete.")


def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def get_start_time():
    """Store timestamp so payload size switches after 7 days."""
    if not os.path.exists(START_FILE):
        with open(START_FILE, "w") as f:
            f.write(str(time.time()))
    with open(START_FILE, "r") as f:
        return float(f.read().strip())


def current_payload_size():
    """10KB first 7 days → 40KB afterward."""
    days = (time.time() - get_start_time()) / 86400.0
    return 10 * 1024 if days < 3 else 40 * 1024


def run_cmd(cmd):
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if result.returncode != 0:
            return f"ERR: {result.stderr}"
        return result.stdout
    except Exception as e:
        return f"EXCEPTION: {e}"


# ---------------- DNS Test ----------------
def dns_test():
    for domain in DNS_DOMAINS:
        for _ in range(7):
            log(f"DNS lookup for {domain} ...")
            try:
                result = socket.gethostbyname_ex(domain)
                log(f"{domain} resolved to {result[2]}")
            except Exception as e:
                log(f"DNS error for {domain}: {e}")


# ---------------- Ping Test ----------------
def ping_test():
    for host in PING_HOSTS:
        log(f"Pinging {host} ...")
        out = run_cmd(["ping", "-c", "7", host])
        log(out.strip())


# ---------------- Subnet Scan ----------------
def subnet_scan():
    log(f"Scanning subnet {SUBNET_BASE}.0/24 ...")
    out = run_cmd(["nmap", "-sn", f"{SUBNET_BASE}.0/24"])
    log(out.strip())


# ---------------- Port Scan ----------------
def port_scan():
    log(f"Port scanning subnet {PORT_SCAN_SUBNET}.0/24 ...")
    out = run_cmd(["nmap", "-p-", f"{PORT_SCAN_SUBNET}.0/24"])
    log(out.strip())


# ---------------- Payload Sending ----------------
def send_payload():
    size = current_payload_size()
    log(f"Sending payload of {size} bytes to {PAYLOAD_URL} ...")
    try:
        data = b"A" * size
        r = requests.post(PAYLOAD_URL, data=data)
        log(f"Payload status: {r.status_code}")
    except Exception as e:
        log(f"Payload error: {e}")


# ---------------- Run One Full Cycle ----------------
def run_cycle():
    log("===== Running network test cycle =====")

    dns_test()       # <-- NEW first step
    ping_test()
    subnet_scan()
    port_scan()
    send_payload()

    log("===== Cycle complete =====")


# ---------------- Main Infinite Loop ----------------
# Run a one-time health check before entering the main loop.
health_check()

while True:
    run_cycle()
    time.sleep(INTERVAL_SECONDS)
