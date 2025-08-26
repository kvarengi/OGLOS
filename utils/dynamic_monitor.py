#!/usr/bin/env python3
"""
Dynamic system monitor for Python_Bot

Logs CPU, RAM, Disk, network deltas, top-N memory processes, and Server 228 status
to a rolling log file for time-series observation.

Usage:
  python utils/dynamic_monitor.py --interval 5 --top 5 --outfile monitor_228.log
"""

import argparse
import json
import os
import time
from datetime import datetime

import psutil

try:
    # Optional: status from Server 228 integration if available
    from security.server_228_integration import server_228  # type: ignore
except Exception:
    server_228 = None  # type: ignore


def get_net_deltas(prev):
    now = psutil.net_io_counters()
    if prev is None:
        return now, {"bytes_sent": 0, "bytes_recv": 0}
    return now, {
        "bytes_sent": max(0, now.bytes_sent - prev.bytes_sent),
        "bytes_recv": max(0, now.bytes_recv - prev.bytes_recv),
    }


def snapshot(top_n: int) -> dict:
    cpu = psutil.cpu_percent(interval=None)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent

    procs = []
    for p in psutil.process_iter(attrs=["pid", "name", "memory_percent", "cpu_percent"]):
        info = p.info
        procs.append(
            {
                "pid": info.get("pid"),
                "name": info.get("name"),
                "mem_pct": round(float(info.get("memory_percent") or 0.0), 2),
                "cpu_pct": round(float(info.get("cpu_percent") or 0.0), 2),
            }
        )
    procs.sort(key=lambda x: x["mem_pct"], reverse=True)
    top = procs[: max(1, top_n)]

    server = None
    if server_228 is not None:
        try:
            server = server_228.get_server_status()
        except Exception as e:
            server = {"error": f"server_228_status_failed: {e}"}

    return {
        "ts": datetime.utcnow().isoformat() + "Z",
        "cpu_pct": cpu,
        "ram_pct": mem,
        "disk_pct": disk,
        "top_mem_procs": top,
        "server_228": server,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--interval", type=int, default=int(os.getenv("MONITOR_INTERVAL", 5)))
    parser.add_argument("--top", type=int, default=int(os.getenv("MONITOR_TOP", 5)))
    parser.add_argument(
        "--outfile", type=str, default=os.getenv("MONITOR_OUT", "monitor_228.log")
    )
    args = parser.parse_args()

    print(
        f"[monitor] Starting dynamic monitor: interval={args.interval}s, top={args.top}, outfile={args.outfile}"
    )

    # Prepare file header if new
    if not os.path.exists(args.outfile):
        with open(args.outfile, "w", encoding="utf-8") as f:
            f.write("# Dynamic monitor log\n")

    prev_net = None
    while True:
        now = snapshot(args.top)
        prev_net, deltas = get_net_deltas(prev_net)
        now["net_deltas"] = deltas

        line = json.dumps(now, ensure_ascii=False)
        with open(args.outfile, "a", encoding="utf-8") as f:
            f.write(line + "\n")

        # Optional console heartbeat
        print(
            f"[monitor] {now['ts']} CPU={now['cpu_pct']}% RAM={now['ram_pct']}% Disk={now['disk_pct']}% "
            f"net+↑{deltas['bytes_sent']}B ↓{deltas['bytes_recv']}B"
        )
        time.sleep(max(1, args.interval))


if __name__ == "__main__":
    main()



