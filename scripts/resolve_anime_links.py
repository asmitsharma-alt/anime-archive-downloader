#!/usr/bin/env python3
"""
Anime Link Resolver & Scraper
=============================
Extracts high-speed direct stream links from HubCloud, Codedew, GamerXyt, and PixelDrain.
Bypasses intermediate ads and countdowns.
"""

import os
import re
import sys
import json
import argparse
import urllib.request
import urllib.parse

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}

def resolve_codedew_zipper(url):
    """Bypasses codedew ad interstitial with ad_done=1 flag."""
    parsed = urllib.parse.urlparse(url)
    qs = urllib.parse.parse_qs(parsed.query)
    target_param = qs.get('url', [''])[0]
    if target_param:
        return urllib.parse.unquote(target_param)
    return url

def fetch_page(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode('utf-8', errors='ignore')

def resolve_hubcloud(url):
    """Scrapes direct download links from HubCloud / GamerXyt landing page."""
    html = fetch_page(url)
    results = {}

    # 1. Cloudflare R2
    r2_matches = re.findall(r'href=[\'"](https://[a-f0-9]+\.r2\.cloudflarestorage\.com/[^\'"]+)[\'"]', html)
    if r2_matches:
        results['cloudflare_r2'] = r2_matches[0].replace('&amp;', '&')

    # 2. PixelDrain
    pd_matches = re.findall(r'href=[\'"](https://pixeldrain\.com/[^\'"]+)[\'"]', html)
    if pd_matches:
        pd_url = pd_matches[0]
        if '/u/' in pd_url:
            file_id = pd_url.split('/u/')[-1].split('?')[0]
            results['pixeldrain'] = f"https://pixeldrain.com/api/file/{file_id}"
        else:
            results['pixeldrain'] = pd_url

    # 3. Google UserContent / Pixel HubCloud
    gh_matches = re.findall(r'href=[\'"](https://pixel\.hubcloud\.ist/\?id=[^\'"]+)[\'"]', html)
    if gh_matches:
        results['google_proxy'] = gh_matches[0]

    # 4. Fallback direct stream links
    dl_matches = re.findall(r'href=[\'"](https?://[^\'"]+\.(?:mp4|mkv|zip))[\'"]', html)
    if dl_matches:
        results['direct_files'] = dl_matches

    return results

def main():
    parser = argparse.ArgumentParser(description="Resolve & bypass anime download links")
    parser.add_argument("--url", required=True, help="Target URL (Codedew, HubCloud, GamerXyt, or PixelDrain)")
    parser.add_argument("--output", default=None, help="Output JSON file path")
    args = parser.parse_args()

    url = args.url.strip()
    print(f"[*] Resolving: {url}")

    if "codedew.com/zipper" in url:
        url = resolve_codedew_zipper(url)
        print(f"[*] Bypassed zipper to: {url}")

    if "pixeldrain.com/u/" in url:
        file_id = url.split("/u/")[-1].split("?")[0]
        direct_url = f"https://pixeldrain.com/api/file/{file_id}"
        resolved = {"pixeldrain_direct": direct_url}
    elif "hubcloud" in url or "gamerxyt" in url:
        resolved = resolve_hubcloud(url)
    else:
        resolved = {"url": url}

    print("\n[+] Resolved Links:")
    for k, v in resolved.items():
        print(f"  - {k}: {v}")

    if args.output:
        out_path = os.path.abspath(args.output)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(resolved, f, indent=2)
        print(f"\n[✓] Results saved to: {out_path}")

if __name__ == "__main__":
    main()
