#!/usr/bin/env python3
"""Conservative local-only HTTP concurrency smoke test for LipaRahisi."""
import argparse
import concurrent.futures
import statistics
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--path", default="/api/health")
    parser.add_argument("--users", type=int, default=5)
    parser.add_argument("--requests", type=int, default=50)
    args = parser.parse_args()

    parsed = urlsplit(args.base_url)
    if parsed.scheme not in ("http", "https") or parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise SystemExit("Safety stop: load tests are restricted to localhost/127.0.0.1/::1.")
    if args.users < 1 or args.users > 100 or args.requests < 1 or args.requests > 5000:
        raise SystemExit("Limits: users 1-100; requests 1-5000.")
    url = args.base_url.rstrip("/") + "/" + args.path.lstrip("/")

    def one(_):
        started = time.perf_counter()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LipaRahisi-Local-Load-Smoke/1.0"})
            with urllib.request.urlopen(req, timeout=10) as response:
                response.read(4096)
                return response.status, (time.perf_counter() - started) * 1000, None
        except urllib.error.HTTPError as exc:
            return exc.code, (time.perf_counter() - started) * 1000, str(exc)
        except Exception as exc:
            return 0, (time.perf_counter() - started) * 1000, str(exc)

    started = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.users) as pool:
        results = list(pool.map(one, range(args.requests)))
    elapsed = time.perf_counter() - started
    latencies = sorted(item[1] for item in results)
    failures = [item for item in results if item[0] < 200 or item[0] >= 400]
    p95 = latencies[min(len(latencies) - 1, int(0.95 * len(latencies)))]
    print({
        "target": url, "users": args.users, "requests": args.requests,
        "elapsed_seconds": round(elapsed, 3),
        "requests_per_second": round(args.requests / elapsed, 2) if elapsed else 0,
        "successes": args.requests - len(failures), "failures": len(failures),
        "latency_ms_p50": round(statistics.median(latencies), 2),
        "latency_ms_p95": round(p95, 2),
        "latency_ms_max": round(max(latencies), 2),
        "sample_errors": [str(item[2])[:180] for item in failures[:5]],
    })
    if failures:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
