#!/bin/zsh
cd "$(dirname "$0")"
while pgrep -f deep_crawl.py >/dev/null; do sleep 30; done
echo "== hizli tarama" && python3 crawl_emails.py > crawl2.log 2>&1 && tail -1 crawl2.log
echo "== derin tarama" && python3 deep_crawl.py > deep2.log 2>&1 && tail -1 deep2.log
echo "== siniflandirma" && python3 reclassify.py
