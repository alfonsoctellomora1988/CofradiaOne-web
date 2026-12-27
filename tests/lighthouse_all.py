"""Run local Lighthouse audits; reports are stored outside the repository by default."""
import argparse
import datetime
import json
import pathlib
import subprocess
import urllib.request
import shutil
import sys

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--device", choices=["mobile", "desktop", "both"], default="mobile")
    parser.add_argument("--pages", nargs="+", help="solo estas páginas")
    parser.add_argument("--output", type=pathlib.Path, default=pathlib.Path.home() / "Downloads" / ("CofradiaOne-Lighthouse-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")))
    args = parser.parse_args()
    if not shutil.which("npx"):
        sys.exit("STOP: Node.js/npm (npx) is required.")
    pages = ["index.html", "solucion.html", "funcionalidades.html", "nosotros.html", "recursos.html", "contacto.html", "planes.html"]
    pages = args.pages or pages
    devices = ["mobile", "desktop"] if args.device == "both" else [args.device]
    args.output.mkdir(parents=True, exist_ok=True)
    categories = ["performance", "accessibility", "best-practices", "seo"]
    rows = []
    failed = False
    for device in devices:
        for page in pages:
            url = args.url.rstrip("/") + "/" + page
            target = (args.output / (page.removesuffix(".html") + "-" + device + ".json")).resolve()
            print(f"Auditing {device}: {url}", flush=True)
            row = {"page": page, "device": device}
            try:
                with urllib.request.urlopen(url, timeout=10) as response:
                    if response.status != 200:
                        raise RuntimeError(f"HTTP {response.status}")
                cmd = ["npx", "--yes", "lighthouse@12.8.2", url, "--only-categories=" + ",".join(categories), "--output=json", "--output-path=" + str(target), "--chrome-flags=--headless", "--quiet"]
                if device == "desktop":
                    cmd.append("--preset=desktop")
                subprocess.run(cmd, check=True, timeout=300)
                report = json.loads(target.read_text())
                if report.get("runtimeError"):
                    raise RuntimeError(str(report["runtimeError"]))
                for cat in categories:
                    score = report["categories"][cat]["score"]
                    if score is None:
                        raise RuntimeError("Missing score: " + cat)
                    row[cat] = round(score * 100)
                row["lcp_ms"] = round(report["audits"]["largest-contentful-paint"]["numericValue"])
                row["status"] = "PASS" if row["performance"] >= 95 and row["accessibility"] == 100 and row["best-practices"] == 100 else "REVIEW"
                failed |= row["status"] != "PASS"
            except Exception as exc:
                row.update(status="ERROR", error=str(exc))
                failed = True
            rows.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    (args.output / "summary.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    print("Reports:", args.output)
    return int(failed)

if __name__ == "__main__":
    sys.exit(main())
