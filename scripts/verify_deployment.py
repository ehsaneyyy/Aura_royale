import argparse
import json
import sys
import urllib.error
import urllib.request

SLUGS = [
    "velvet-oud-car-perfume",
    "midnight-amber-car-perfume",
    "citrus-aria-car-perfume",
    "aqua-vetiver-car-perfume",
    "white-musk-bloom-car-perfume",
    "velvet-oud-attar-oil",
    "white-musk-attar-oil",
    "aqua-vetiver-body-spray",
    "rose-elixir-body-spray",
]
TIMEOUT_SECONDS = 90


def fetch(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, response.headers, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers, exc.read()
    except Exception as exc:
        return None, {}, str(exc).encode()


def report(ok, label, detail=""):
    suffix = f" ({detail})" if detail else ""
    print(f"{'PASS' if ok else 'FAIL'} {label}{suffix}")
    return ok


def main():
    parser = argparse.ArgumentParser(description="Verify a deployed Aura Royale storefront and API.")
    parser.add_argument("--frontend", required=True, help="https://your-project.vercel.app")
    parser.add_argument("--api", required=True, help="https://your-service.onrender.com")
    args = parser.parse_args()

    frontend = args.frontend.rstrip("/")
    api = args.api.rstrip("/")
    results = []

    status, _, body = fetch(f"{api}/health")
    health_ok = status == 200 and json.loads(body or b"{}").get("status") == "ok"
    results.append(report(health_ok, "API health", f"status={status}"))

    status, _, body = fetch(f"{api}/api/v1/product?page_size=50")
    products_ok = status == 200
    items = []
    if products_ok:
        items = json.loads(body).get("items", [])
        products_ok = len(items) >= len(SLUGS)
    results.append(report(products_ok, "API catalog", f"products={len(items)}"))

    by_slug = {item.get("slug"): item for item in items}
    missing = [slug for slug in SLUGS if slug not in by_slug]
    results.append(report(not missing, "Catalog slugs", ", ".join(missing) if missing else "all 9 present"))

    bad_images = []
    for slug in SLUGS:
        item = by_slug.get(slug, {})
        expected = f"/images/products/{slug}.jpg"
        if item.get("image_url") != expected:
            bad_images.append(f"{slug}={item.get('image_url')}")
    results.append(report(not bad_images, "API image URLs", "; ".join(bad_images) if bad_images else "all 9 match"))

    status, _, body = fetch(f"{frontend}/")
    results.append(report(status == 200 and len(body) > 0, "Frontend homepage", f"status={status}"))

    for slug in SLUGS:
        url = f"{frontend}/images/products/{slug}.jpg"
        status, headers, body = fetch(url)
        content_type = headers.get("Content-Type", "")
        ok = status == 200 and "image/jpeg" in content_type and len(body) > 200_000
        results.append(report(ok, f"Image {slug}", f"status={status} bytes={len(body)}"))

    status, headers, _ = fetch(
        f"{api}/api/v1/product?page_size=1",
        headers={"Origin": frontend},
    )
    allowed_origin = headers.get("Access-Control-Allow-Origin")
    cors_ok = status == 200 and allowed_origin in {frontend, "*"}
    results.append(report(cors_ok, "CORS allowlist", f"origin={allowed_origin}"))

    if all(results):
        print("Deployment checks passed. Complete a Razorpay test checkout in the storefront.")
        return 0
    print("Some deployment checks failed. Fix the items above and rerun this script.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
