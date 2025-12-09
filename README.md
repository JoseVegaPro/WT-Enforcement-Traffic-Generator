# WT1 Automated Network Probe

WT1 is a Termux-friendly network diagnostics agent that loops forever without user intervention. It validates connectivity, discovers hosts, sweeps ports, pushes a payload to a webhook, and writes a complete log every 30 minutes so you can audit performance while the Android device stays tucked away.

---

## 1. Overview

WT1 continuously performs:

- DNS reliability tests (7 lookups per domain)
- ICMP latency checks (7 pings per host)
- Subnet discovery with `nmap -sn`
- Full TCP sweep with `nmap -p-`
- Payload upload tests (size increases from 10 KB to 40 KB after day three)
- Continuous logging and sleeping for 30 minutes between cycles

The agent runs under Termux on Android using `nohup` so it survives screen locks, app closures, and `scrcpy` disconnects. Disable battery optimization for Termux to ensure it keeps running.

---

## 2. Key Features

### DNS Testing
- Domains tested each cycle:
  - insert your domain
  - insert your domain
  - insert your domain
- Seven DNS queries per domain with OK/FAIL logging.

### Ping Testing
- Targets:
  - `8.8.8.8`
  - `1.1.1.1`
  - `9.9.9.9`
- Seven pings per target with latency and packet-loss summaries.

### Subnet Host Discovery
- Forced subnet: `10.19.89.0/24`
- Command: `nmap -sn 10.19.89.0/24`
- Captures active hosts, MACs, and vendor strings.

### Full Port Scan
- Command: `nmap -p- 10.19.89.0/24`
- Identifies open TCP ports across the entire subnet.

### Payload Testing
- POST request destination: insert Payload URL
- Payload sizing:
  - Days 0–3: 10 KB
  - Day 4 onward: 40 KB

### Startup Health Check
Before entering the main loop, WT1 verifies:
- `ping` binary availability
- `nmap` binary availability
- Functioning DNS resolution
- Reachable webhook POST target

Failures are logged as WARN events; execution proceeds regardless.

### Logging
- Test cycles write to `~/net_test.log`.
- `nohup` output is stored in `~/nohup.out`.

---

## 3. Termux Environment Setup

```bash
pkg update && pkg upgrade -y
pkg install python nmap inetutils iproute2 curl -y
pip install requests
```

Disable Android battery optimization:

```
Settings → Apps → Termux → Battery → Unrestricted
```

---

## 4. Running WT1

Foreground testing:

```bash
python3 wt1.py
```

Background (set-and-forget):

```bash
nohup python3 wt1.py &
```

Verifications:

```bash
ps aux | grep wt1.py
tail -f net_test.log
```

Background workflow recap:

1. ✅ Make sure no previous instance is running  
   ```bash
   pkill -f wt1.py
   ```
2. ✅ Start the script with `nohup`  
   ```bash
   nohup python3 wt1.py &
   ```
   The shell will return lines like:
   ```
   [1] 12345
   nohup: ignoring input and appending output to 'nohup.out'
   ```
3. ✅ Confirm it is running  
   ```bash
   ps aux | grep wt1.py
   ```
4. ✅ Watch logs live (optional)  
   ```bash
   tail -f net_test.log
   tail -f nohup.out
   ```

---

## 5. File Layout

- Script: `wt1.py`
- Location on device: `/data/data/com.termux/files/home/`

---

## 6. Cycle Flow (Every 30 Minutes)

1. DNS testing: 21 lookups (3 domains × 7 queries)
2. Ping testing: 21 pings (3 hosts × 7 pings)
3. Subnet discovery: `nmap -sn 10.19.89.0/24`
4. Full port scan: `nmap -p- 10.19.89.0/24`
5. Payload POST to webhook
6. Results appended to log
7. Sleep 30 minutes
8. Repeat indefinitely

---

## 7. Stability Notes & Enhancements

WT1 keeps running if:
- The device is locked
- `scrcpy` disconnects
- The Termux UI is closed

Requirements:
- Battery optimization disabled
- Script started with `nohup`

Optional future work:
- Termux:Boot auto-start
- Watchdog/self-restart logic
- Log rotation and cloud uploads
- JSON export mode
- Speedtest integration

---

## 8. Development Checklist

- [ ] Customize the three DNS targets (`insert your domain`)
- [ ] Replace the placeholder payload endpoint (`insert Payload URL`)
- [ ] Adjust subnet range or timing if your deployment differs
- [ ] Consider telemetry, alerting, or additional protocol tests as needed
