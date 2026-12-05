import os, re, json, urllib.request, urllib.parse
from html import unescape

TOKEN = os.environ['TELEGRAM_BOT_TOKEN']
CHAT_ID = os.environ['TELEGRAM_CHAT_ID']
CHANNELS = ['offerte_amazon_italia', 'amazon_offerte_italia', 'offerte_low_cost']
SEEN_FILE = 'seen.json'

AMAZON_RE = re.compile(r'https?://(?:www\.)?amazon\.it/\S+', re.I)
PERCENT_RE = re.compile(r'(?:-\s*)?(\d{2,3})\s*%')
PRICE_RE = re.compile(r'(?:€|EUR)\s*(\d+[.,]?\d*)', re.I)


def send(text):
    data = urllib.parse.urlencode({'chat_id': CHAT_ID, 'text': text, 'disable_web_page_preview': 'false'}).encode()
    req = urllib.request.Request(f'https://api.telegram.org/bot{TOKEN}/sendMessage', data=data)
    urllib.request.urlopen(req, timeout=20).read()


def load_seen():
    try:
        with open(SEEN_FILE, encoding='utf-8') as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def get_posts(channel):
    url = f'https://t.me/s/{channel}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        html = urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'ignore')
    except Exception as e:
        print(f'Canale non leggibile {channel}: {e}')
        return []
    chunks = re.findall(r'<div class="tgme_widget_message_wrap.*?</div>\s*</div>', html, re.S)
    posts = []
    for chunk in chunks:
        msg = re.search(r'data-post="([^"]+)"', chunk)
        if not msg:
            continue
        text_match = re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', chunk, re.S)
        body = unescape(re.sub(r'<[^>]+>', ' ', text_match.group(1))) if text_match else ''
        link = AMAZON_RE.search(chunk)
        if link:
            posts.append((msg.group(1), re.sub(r'\s+', ' ', body).strip(), unescape(link.group(0))))
    return posts


def qualifies(body):
    percents = [int(x) for x in PERCENT_RE.findall(body)]
    if any(p >= 80 for p in percents):
        return True
    prices = [float(x.replace(',', '.')) for x in PRICE_RE.findall(body)]
    return len(prices) >= 2 and max(prices) > 0 and (max(prices) - min(prices)) / max(prices) >= 0.80


def main():
    seen = load_seen()
    for channel in CHANNELS:
        for post_id, body, link in get_posts(channel):
            key = f'{channel}/{post_id}'
            if key in seen or not qualifies(body):
                continue
            send('🚨 Possibile sconto ≥80%\n\n' + body[:2500] + '\n\n' + link + '\n\nVerifica prezzo, venditore e storico prima di acquistare.')
            seen.add(key)
    with open(SEEN_FILE, 'w', encoding='utf-8') as f:
        json.dump(sorted(seen), f, ensure_ascii=False, indent=2)

if __name__ == '__main__':
    main()
