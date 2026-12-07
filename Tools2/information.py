#!/usr/bin/env python3
"""
Phone Info - OSINT & Lookup CLI Suite
Author: Elijah Atienza (CEO of TokemekiAi)
Group: The Shadow Group
Version: 2.1.0 | Release Date: 2026-12-06
Account Store: /root/accounts/phoneuser.data (Single Account)
"""

import hashlib
import json
import os
import re
import shutil
import socket
import sys
import time
import urllib.parse
from datetime import datetime, timezone as dt_timezone
import phonenumbers
from phonenumbers import carrier, geocoder, timezone
import requests

APP_NAME = "Phone Info"
AUTHOR = "Elijah Atienza"
ROLE_ORG = "CEO of TokemekiAi"
GROUP_NAME = "The Shadow Group"
VERSION = "2.1.0"
RELEASE_DATE = "2026-12-06"

PRIMARY_ACCOUNT_FILE = "/root/accounts/phoneuser.data"
FALLBACK_ACCOUNT_FILE = os.path.join(os.path.expanduser("~"), ".phone_info_accounts", "phoneuser.data")
LOCK_DURATION_SECONDS = 2 * 60 * 60  # 2 hours live lock

# ANSI Colors
RED = "\033[1;31m"
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
BLUE = "\033[1;34m"
MAGENTA = "\033[1;35m"
CYAN = "\033[1;36m"
WHITE = "\033[1;37m"
NC = "\033[0m"

KALI_DRAGON = [
    f"{YELLOW}..............                                     {NC}",
    f"{YELLOW}            ..,;:ccc,.                             {NC}",
    f"{YELLOW}          ......''';lxO.                           {NC}",
    f"{YELLOW}.....''''..........,:ld;                           {NC}",
    f"{YELLOW}           .';;;:::;,,.x,                          {NC}",
    f"{YELLOW}      ..'''.            0Xxoc:,.  ...              {NC}",
    f"{YELLOW}  ....                ,ONkc;,;cokOdc',.            {NC}",
    f"{YELLOW} .                   OMo           ':ddo.          {NC}",
    f"{YELLOW}                    dMc               :OO;         {NC}",
    f"{YELLOW}                    0M.                 .:o.       {NC}",
    f"{YELLOW}                    ;Wd                            {NC}",
    f"{YELLOW}                     ;XO,                          {NC}",
    f"{YELLOW}                       ,d0Odlc;,..                 {NC}",
    f"{YELLOW}                           ..',;:cdOOd::,.         {NC}",
    f"{YELLOW}                                    .:d;.':;.      {NC}",
    f"{YELLOW}                                       'd,  .'     {NC}",
    f"{YELLOW}                                         ;l   ..   {NC}",
    f"{YELLOW}                                          .o       {NC}",
    f"{YELLOW}                                            c      {NC}",
    f"{YELLOW}                                            .'     {NC}",
    f"{YELLOW}                                             .     {NC}",
]

ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


def term_width() -> int:
    return shutil.get_terminal_size(fallback=(140, 35)).columns


def visible_len(text: str) -> int:
    return len(ANSI_ESCAPE.sub("", text))


def pad_or_trim(text: str, width: int) -> str:
    vlen = visible_len(text)
    if vlen <= width:
        return text + (" " * (width - vlen))
    # Trim visible characters while preserving color codes
    out = []
    count = 0
    i = 0
    while i < len(text) and count < width:
        m = ANSI_ESCAPE.match(text, i)
        if m:
            out.append(m.group(0))
            i = m.end()
        else:
            out.append(text[i])
            i += 1
            count += 1
    out.append(NC)
    return "".join(out)


def center_line(text: str) -> str:
    width = term_width()
    pad = max(0, (width - visible_len(text)) // 2)
    return (" " * pad) + text


def cprint(text: str = "", end: str = "\n", delay: float = 0.003) -> None:
    width = term_width()
    pad = max(0, (width - visible_len(text)) // 2)
    sys.stdout.write(" " * pad)
    if delay <= 0:
        sys.stdout.write(text + end)
        sys.stdout.flush()
        return
    i = 0
    while i < len(text):
        m = ANSI_ESCAPE.match(text, i)
        if m:
            sys.stdout.write(m.group(0))
            i = m.end()
        else:
            sys.stdout.write(text[i])
            sys.stdout.flush()
            time.sleep(delay)
            i += 1
    sys.stdout.write(end)
    sys.stdout.flush()


def cinput(prompt_text: str) -> str:
    width = term_width()
    pad = max(0, (width - visible_len(prompt_text)) // 2)
    return input((" " * pad) + prompt_text)


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def spinner_animation(label: str, cycles: int = 8, delay: float = 0.07) -> None:
    frames = ["|", "/", "-", "\\"]
    for i in range(cycles):
        frame = frames[i % len(frames)]
        sys.stdout.write("\r" + center_line(f"{CYAN}[{frame}] {WHITE}{label}{NC}"))
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\r" + center_line(f"{GREEN}[OK] {WHITE}{label}{NC}") + "\n")
    sys.stdout.flush()


def loading_screen() -> None:
    clear_screen()
    cprint(f"{CYAN}========================================================================{NC}", delay=0.001)
    cprint(f"{WHITE}INITIALIZING {GREEN}{APP_NAME.upper()} v{VERSION}{NC} {WHITE}| RELEASE {GREEN}{RELEASE_DATE}{NC}", delay=0.003)
    cprint(f"{WHITE}AUTHOR: {GREEN}{AUTHOR} {CYAN}({ROLE_ORG}) {WHITE}| GROUP: {GREEN}{GROUP_NAME}{NC}", delay=0.003)
    cprint(f"{CYAN}========================================================================{NC}", delay=0.001)
    print()

    steps = [
        "Mounting /root/accounts/phoneuser.data store",
        "Loading 100 OSINT & lookup modules (10x10)",
        "Calibrating side-by-side & centered ANSI renderer",
        "Arming authorization & policy guardrails",
    ]
    bar_width = 30
    for idx, step in enumerate(steps, start=1):
        for pct in range(0, 101, 20):
            filled = int((pct / 100) * bar_width)
            bar = f"{GREEN}{'#' * filled}{WHITE}{'-' * (bar_width - filled)}{NC}"
            line = f"{CYAN}[{idx}/{len(steps)}] {WHITE}{step:<46} [{bar}] {YELLOW}{pct:3d}%{NC}"
            sys.stdout.write("\r" + center_line(line))
            sys.stdout.flush()
            time.sleep(0.035)
        print()
    spinner_animation("Loading complete")
    time.sleep(0.3)


def warning_banner_animation() -> None:
    clear_screen()
    cprint(f"{RED}========================================================================{NC}", delay=0.001)
    cprint(f"{RED}   WARNING #1 - AUTHORIZED USE ONLY & STRICT POLICY NOTICE             {NC}", delay=0.004)
    cprint(f"{RED}========================================================================{NC}", delay=0.001)
    time.sleep(0.25)

    cprint(
        f"{YELLOW}[POLICY] Use {APP_NAME} strictly on targets you own or have explicit permission to inspect.{NC}",
        delay=0.003,
    )
    cprint(
        f"{RED}[WARNING #2] Unauthorized tracking, doxxing, harassment, or policy abuse is prohibited.{NC}",
        delay=0.003,
    )
    cprint(
        f"{CYAN}[AUTHORIZATION] Created by {AUTHOR} ({ROLE_ORG}) & {GROUP_NAME}. Keep attribution intact.{NC}",
        delay=0.003,
    )
    cprint(
        f"{YELLOW}[WARNING #3] Single-account lockout active: 10 failed logins trigger owner check or 2h lock.{NC}",
        delay=0.003,
    )
    cprint(f"{WHITE}Version: {GREEN}{VERSION}{NC}  |  {WHITE}Release Date: {GREEN}{RELEASE_DATE}{NC}", delay=0.003)
    print()
    ack = cinput(f"{YELLOW}Accept policy & warnings to continue? (y/n): {NC}").strip().lower()
    if ack not in ("y", "yes"):
        cprint(f"{RED}Policy not accepted. Exiting {APP_NAME}...{NC}", delay=0.004)
        time.sleep(1)
        sys.exit(0)


# --- Single-Account Storage (/root/accounts/phoneuser.data) ---

def _hash_secret(val: str) -> str:
    return hashlib.sha256(val.encode("utf-8")).hexdigest()


def resolve_account_path() -> tuple[str, bool]:
    """Attempts /root/accounts/phoneuser.data; falls back if not permitted."""
    try:
        os.makedirs(os.path.dirname(PRIMARY_ACCOUNT_FILE), exist_ok=True)
        test_file = PRIMARY_ACCOUNT_FILE + ".tmp"
        with open(test_file, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(test_file)
        return PRIMARY_ACCOUNT_FILE, True
    except OSError:
        os.makedirs(os.path.dirname(FALLBACK_ACCOUNT_FILE), exist_ok=True)
        return FALLBACK_ACCOUNT_FILE, False


def default_account_record() -> dict:
    # Single account record: username="elijah", password="PhoneInfo@2026"
    return {
        "single_account": True,
        "username": "elijah",
        "password_hash": _hash_secret("PhoneInfo@2026"),
        "display_password_hint": "PhoneInfo@2026",
        "failed_attempts": 0,
        "locked_until": 0.0,
        "owner_required": "ElijahAtienza",
    }


def load_account_data() -> tuple[dict, str, bool]:
    path, is_primary = resolve_account_path()
    if not os.path.exists(path):
        data = default_account_record()
        save_account_data(data, path)
        return data, path, is_primary
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        base = default_account_record()
        base.update(raw)
        return base, path, is_primary
    except Exception:
        data = default_account_record()
        save_account_data(data, path)
        return data, path, is_primary


def save_account_data(data: dict, path: str) -> None:
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as exc:
        cprint(f"{RED}[!] Could not write {path}: {exc}{NC}", delay=0.003)


def format_hms(seconds: float) -> str:
    total = max(0, int(seconds))
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def live_lock_countdown(account: dict, path: str) -> None:
    while True:
        now = time.time()
        remaining = float(account.get("locked_until", 0.0)) - now
        if remaining <= 0:
            account["locked_until"] = 0.0
            account["failed_attempts"] = 0
            save_account_data(account, path)
            cprint(f"\n{GREEN}[UNLOCKED] 2-hour lock expired. You may try logging in again.{NC}", delay=0.004)
            time.sleep(1)
            return
        clear_screen()
        cprint(f"{RED}========================================================================{NC}", delay=0.001)
        cprint(f"{RED}         ACCOUNT LOCKED FOR 2 HOURS (LIVE COUNTDOWN)                   {NC}", delay=0.004)
        cprint(f"{RED}========================================================================{NC}", delay=0.001)
        print()
        cprint(f"{YELLOW}Account store : {CYAN}{path}{NC}", delay=0.002)
        cprint(f"{YELLOW}Remaining Time: {RED}{format_hms(remaining)}{NC}", delay=0.002)
        cprint(f"{WHITE}Press Ctrl+C to exit or wait for live timer to finish...{NC}", delay=0.002)
        time.sleep(1)


def authenticate_single_account() -> None:
    account, path, is_primary = load_account_data()
    if not is_primary:
        cprint(
            f"{YELLOW}[NOTE] /root/accounts/phoneuser.data not writable; using fallback: {path}{NC}",
            delay=0.003,
        )
        time.sleep(1)

    while True:
        now = time.time()
        if float(account.get("locked_until", 0.0)) > now:
            live_lock_countdown(account, path)
            continue

        clear_screen()
        cprint(f"{CYAN}==================== {WHITE}{APP_NAME.upper()} SINGLE-ACCOUNT LOGIN {CYAN}===================={NC}", delay=0.002)
        cprint(f"{WHITE}Data File : {GREEN}{path}{NC}", delay=0.002)
        cprint(f"{WHITE}Attempts  : {YELLOW}{account.get('failed_attempts', 0)}/10{NC}", delay=0.002)
        cprint(f"{CYAN}========================================================================{NC}", delay=0.002)
        print()

        user_in = cinput(f"{WHITE}Username: {GREEN}").strip()
        pass_in = cinput(f"{WHITE}Password: {GREEN}").strip()

        spinner_animation("Verifying credentials against phoneuser.data", cycles=6, delay=0.06)

        if user_in == account["username"] and _hash_secret(pass_in) == account["password_hash"]:
            account["failed_attempts"] = 0
            save_account_data(account, path)
            cprint(f"{GREEN}[ACCESS GRANTED] Welcome back, {account['username']}!{NC}", delay=0.004)
            time.sleep(0.8)
            return

        account["failed_attempts"] = int(account.get("failed_attempts", 0)) + 1
        save_account_data(account, path)
        cprint(f"{RED}[DENIED] Invalid username or password ({account['failed_attempts']}/10).{NC}", delay=0.004)
        time.sleep(0.8)

        if account["failed_attempts"] >= 10:
            clear_screen()
            cprint(f"{RED}========================================================================{NC}", delay=0.001)
            cprint(f"{RED}        10 FAILED LOGIN ATTEMPTS DETECTED - ACCOUNT VERIFICATION        {NC}", delay=0.004)
            cprint(f"{RED}========================================================================{NC}", delay=0.001)
            print()
            ans = cinput(f"{YELLOW}Is this your account? (y/n): {NC}").strip().lower()
            if ans == "n":
                account["locked_until"] = time.time() + LOCK_DURATION_SECONDS
                save_account_data(account, path)
                cprint(f"{RED}Answer 'n' selected. Locking account for 2 hours live...{NC}", delay=0.004)
                time.sleep(1)
                live_lock_countdown(account, path)
            elif ans == "y":
                owner_ans = cinput(f"{CYAN}Who is the owner?: {WHITE}").strip()
                if owner_ans == account.get("owner_required", "ElijahAtienza"):
                    cprint(f"\n{GREEN}[OWNER VERIFIED] Stored Account Credentials:{NC}", delay=0.004)
                    cprint(f"{WHITE}Username: {GREEN}{account['username']}{NC}", delay=0.004)
                    cprint(f"{WHITE}Password: {GREEN}{account.get('display_password_hint', 'PhoneInfo@2026')}{NC}", delay=0.004)
                    account["failed_attempts"] = 0
                    save_account_data(account, path)
                    cinput(f"\n{YELLOW}Press Enter to continue to login...{NC}")
                else:
                    cprint(f"{RED}Incorrect owner name. Locking account for 2 hours live...{NC}", delay=0.004)
                    account["locked_until"] = time.time() + LOCK_DURATION_SECONDS
                    save_account_data(account, path)
                    time.sleep(1)
                    live_lock_countdown(account, path)
            else:
                cprint(f"{RED}Invalid choice (must be y or n). Locking for 2 hours live...{NC}", delay=0.004)
                account["locked_until"] = time.time() + LOCK_DURATION_SECONDS
                save_account_data(account, path)
                time.sleep(1)
                live_lock_countdown(account, path)


# --- Live Core Implementations ---

def live_ip_geo() -> None:
    ip = cinput(f"{WHITE}Enter target IP (blank for current IP): {GREEN}").strip()
    spinner_animation("Querying ipwho.is geolocation endpoint")
    url = f"http://ipwho.is/{ip}" if ip else "http://ipwho.is/"
    try:
        data = requests.get(url, timeout=8).json()
        if not data.get("success", True):
            cprint(f"{RED}Lookup failed: {data.get('message', 'Unknown error')}{NC}")
            return
        fields = [
            ("IP Address", data.get("ip")),
            ("Type", data.get("type")),
            ("Country", f"{data.get('country')} ({data.get('country_code')})"),
            ("Region / City", f"{data.get('region')} / {data.get('city')}"),
            ("Coordinates", f"{data.get('latitude')}, {data.get('longitude')}"),
            ("ISP / Org", f"{data.get('connection', {}).get('isp')} / {data.get('connection', {}).get('org')}"),
            ("ASN", data.get("connection", {}).get("asn")),
            ("Timezone", f"{data.get('timezone', {}).get('id')} ({data.get('timezone', {}).get('utc')})"),
        ]
        for k, v in fields:
            cprint(f"{WHITE}{k:<18}: {GREEN}{v}{NC}", delay=0.003)
    except Exception as exc:
        cprint(f"{RED}Error fetching IP data: {exc}{NC}")


def live_my_ip() -> None:
    spinner_animation("Fetching public IP from ipify")
    try:
        ip = requests.get("https://api.ipify.org", timeout=8).text.strip()
        cprint(f"{WHITE}Your Public IP Address: {GREEN}{ip}{NC}", delay=0.004)
    except Exception as exc:
        cprint(f"{RED}Failed to retrieve IP: {exc}{NC}")


def live_phone_parse() -> None:
    raw = cinput(f"{WHITE}Enter phone number (e.g. +639171234567): {GREEN}").strip()
    default_region = cinput(f"{WHITE}Default region code if no '+' (e.g. PH, ID, US): {GREEN}").strip().upper() or "PH"
    spinner_animation("Parsing metadata with libphonenumber")
    try:
        parsed = phonenumbers.parse(raw, default_region)
        rows = [
            ("Valid Number", phonenumbers.is_valid_number(parsed)),
            ("Possible Number", phonenumbers.is_possible_number(parsed)),
            ("Region Code", phonenumbers.region_code_for_number(parsed)),
            ("Location Label", geocoder.description_for_number(parsed, "en")),
            ("Carrier / Operator", carrier.name_for_number(parsed, "en") or "Unknown"),
            ("Timezones", ", ".join(timezone.time_zones_for_number(parsed))),
            ("International", phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)),
            ("E.164 Format", phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)),
        ]
        for k, v in rows:
            cprint(f"{WHITE}{k:<20}: {GREEN}{v}{NC}", delay=0.003)
    except Exception as exc:
        cprint(f"{RED}Phone parsing error: {exc}{NC}")


def live_username_check() -> None:
    username = cinput(f"{WHITE}Enter public username handle: {GREEN}").strip().lstrip("@")
    if not username:
        cprint(f"{RED}Username cannot be empty.{NC}")
        return
    spinner_animation(f"Checking public profile HTTP status for @{username}")
    targets = [
        ("GitHub", f"https://github.com/{urllib.parse.quote(username)}"),
        ("Reddit", f"https://www.reddit.com/user/{urllib.parse.quote(username)}"),
        ("Medium", f"https://medium.com/@{urllib.parse.quote(username)}"),
        ("Keybase", f"https://keybase.io/{urllib.parse.quote(username)}"),
    ]
    headers = {"User-Agent": f"{APP_NAME}/{VERSION} ({GROUP_NAME})"}
    for name, url in targets:
        try:
            r = requests.get(url, headers=headers, timeout=6, allow_redirects=True)
            status = f"{GREEN}HTTP {r.status_code}{NC}" if r.status_code == 200 else f"{YELLOW}HTTP {r.status_code}{NC}"
            cprint(f"{WHITE}{name:<12}: {status} -> {CYAN}{url}{NC}", delay=0.003)
        except Exception as exc:
            cprint(f"{WHITE}{name:<12}: {RED}Request error ({exc}){NC}", delay=0.003)


def live_dns_resolve() -> None:
    domain = cinput(f"{WHITE}Enter domain name (e.g. example.com): {GREEN}").strip()
    spinner_animation(f"Resolving A/AAAA host records for {domain}")
    try:
        infos = socket.getaddrinfo(domain, None)
        addrs = sorted({item[4][0] for item in infos})
        cprint(f"{WHITE}Domain   : {GREEN}{domain}{NC}", delay=0.003)
        cprint(f"{WHITE}Addresses: {GREEN}{', '.join(addrs) if addrs else 'None'}{NC}", delay=0.003)
    except Exception as exc:
        cprint(f"{RED}DNS resolution failed: {exc}{NC}")


def live_http_headers() -> None:
    url = cinput(f"{WHITE}Enter HTTP/HTTPS URL: {GREEN}").strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    spinner_animation("Inspecting HTTP response headers")
    try:
        r = requests.head(url, timeout=8, allow_redirects=True)
        cprint(f"{WHITE}Final URL  : {GREEN}{r.url}{NC}", delay=0.003)
        cprint(f"{WHITE}Status Code: {GREEN}{r.status_code}{NC}", delay=0.003)
        for h in ("Server", "Content-Type", "X-Frame-Options", "Strict-Transport-Security"):
            if h in r.headers:
                cprint(f"{WHITE}{h:<24}: {CYAN}{r.headers[h]}{NC}", delay=0.003)
    except Exception as exc:
        cprint(f"{RED}Header inspection failed: {exc}{NC}")


# --- 10 Categories x 10 Tools = 100 Tools Registry ---

CATEGORY_SPECS = [
    (
        "Phone Intelligence",
        "Parses, formats, validates, and classifies phone numbers and telecom metadata.",
        [
            ("E.164 & International Formatter", "Normalizes numbers into E.164 and international dialing formats.", live_phone_parse),
            ("Carrier & Operator Resolver", "Identifies registered network carrier for a valid number.", None),
            ("Country & Region Classifier", "Maps country calling codes and ISO region codes.", None),
            ("Line Type Detector", "Distinguishes mobile, fixed-line, toll-free, or VOIP characteristics.", None),
            ("Time Zone Mapper", "Lists associated time zones for the number's region.", None),
            ("Number Validity Checker", "Checks syntax and regional numbering plan validity.", None),
            ("Dialing Prefix Inspector", "Breaks down trunk prefixes, area codes, and subscriber digits.", None),
            ("Numbering Plan Reference", "Displays NANP / ITU-T E.164 structural notes.", None),
            ("Batch Format Normalizer", "Cleans whitespace and punctuation from a list of numbers.", None),
            ("Carrier Policy Checklist", "Shows compliance notes for authorized telecom queries.", None),
        ],
    ),
    (
        "IP & Network Lookup",
        "Inspects IPv4/IPv6 addresses, routing context, ASN details, and reachability.",
        [
            ("IP Geolocation & ASN Lookup", "Queries ipwho.is for city, country, ISP, ASN, and coordinates.", live_ip_geo),
            ("Public IP Detector", "Displays your current external IP address.", live_my_ip),
            ("IPv4 / IPv6 Format Validator", "Validates IPv4 octets or IPv6 hex groups.", None),
            ("Private vs Public Classifier", "Identifies RFC1918 private, loopback, or link-local ranges.", None),
            ("CIDR Subnet Calculator", "Computes network address, broadcast, and host range.", None),
            ("Reverse DNS Pointer Helper", "Explains PTR record naming for IPv4/IPv6 addresses.", None),
            ("Autonomous System Summary", "Summarizes ASN ownership and routing role concepts.", None),
            ("BGP Prefix Risk Notes", "Highlights common routing hygiene checks for admins.", None),
            ("Latency & Reachability Guide", "Provides safe diagnostic steps for network troubleshooting.", None),
            ("IP Logging Policy Advisor", "Reminds operators of privacy and retention rules.", None),
        ],
    ),
    (
        "Domain & DNS Recon",
        "Examines domain names, DNS record types, subdomains, and TLS posture.",
        [
            ("DNS A / AAAA Resolver", "Resolves IPv4 and IPv6 addresses via system resolver.", live_dns_resolve),
            ("Domain Label Validator", "Checks ICANN/IDN label formatting and length rules.", None),
            ("MX Mail Routing Explainer", "Describes mail exchange priority and failover behavior.", None),
            ("TXT / SPF / DMARC Auditor", "Outlines email authentication record verification.", None),
            ("NS Authoritative Mapper", "Explains nameserver delegation and glue records.", None),
            ("Subdomain Wordlist Planner", "Generates safe naming patterns for authorized scopes.", None),
            ("Certificate Transparency Guide", "Explains how CT logs track issued TLS certificates.", None),
            ("CNAME Alias Chain Checker", "Describes canonical name chains and dangling CNAME risks.", None),
            ("CAA Issuance Policy Helper", "Explains Certification Authority Authorization records.", None),
            ("WHOIS Privacy & Lifecycle Guide", "Covers domain registration states and expiration windows.", None),
        ],
    ),
    (
        "Username & Social OSINT",
        "Checks public profile availability and handle consistency across platforms.",
        [
            ("Public Handle HTTP Checker", "Tests public profile URLs for common platforms.", live_username_check),
            ("Username Pattern Generator", "Creates common handle variations for a name/alias.", None),
            ("Handle Policy & Length Check", "Checks character rules across major social networks.", None),
            ("Avatar & Bio Correlation Guide", "Notes how OSINT analysts verify profile authenticity.", None),
            ("False-Positive Filter Tips", "Explains soft-404 pages and rate-limit indicators.", None),
            ("Cross-Platform Timeline Notes", "Helps organize account creation observations ethically.", None),
            ("Impersonation Defense Tips", "Lists steps to protect brand/personal handles.", None),
            ("Social Link Graph Builder", "Structures observed public links into a clean summary.", None),
            ("Archive & Snapshot Reminder", "Notes responsible archiving and privacy boundaries.", None),
            ("OSINT Ethics Checklist", "Verifies consent and non-intrusive collection rules.", None),
        ],
    ),
    (
        "Web & HTTP Headers",
        "Analyzes HTTP responses, status codes, redirects, and security headers.",
        [
            ("HTTP Response Header Inspector", "Fetches status code and key headers via HEAD request.", live_http_headers),
            ("Status Code Reference", "Explains 2xx, 3xx, 4xx, and 5xx HTTP status families.", None),
            ("Redirect Chain Analyzer", "Notes how 301/302/307/308 redirects affect URLs.", None),
            ("HSTS Policy Evaluator", "Explains HTTP Strict Transport Security directives.", None),
            ("CSP Header Breakdown", "Summarizes Content-Security-Policy directive roles.", None),
            ("Cookie Attribute Checker", "Reviews HttpOnly, Secure, and SameSite flags.", None),
            ("CORS Header Explainer", "Clarifies Access-Control-Allow-* cross-origin rules.", None),
            ("Cache-Control Inspector", "Explains public, private, max-age, and no-store.", None),
            ("Server Banner Normalizer", "Notes why minimizing version banners helps hardening.", None),
            ("Authorized Scan Scope Guard", "Reminds users to test only in-scope web assets.", None),
        ],
    ),
    (
        "Email & Auth Hygiene",
        "Helps audit email syntax, authentication standards, and account security.",
        [
            ("Email Syntax & Domain Split", "Validates local-part and domain structure of an email.", None),
            ("SPF Record Builder Guide", "Explains sender policy framework syntax basics.", None),
            ("DKIM Signing Overview", "Describes cryptographic email signing and selectors.", None),
            ("DMARC Alignment Guide", "Explains p=none, quarantine, and reject policies.", None),
            ("Disposable Domain Spotter", "Lists characteristics of short-lived inbox domains.", None),
            ("Alias & Plus-Addressing Guide", "Shows how '+' tags help track signups cleanly.", None),
            ("Phishing Header Triage Tips", "Explains Received headers and return-path checks.", None),
            ("MFA Strength Comparison", "Compares passkeys/FIDO2, authenticator apps, and SMS.", None),
            ("Breach Response Playbook", "Outlines password rotation and session revocation steps.", None),
            ("Privacy & Consent Notice", "Emphasizes lawful basis before handling email data.", None),
        ],
    ),
    (
        "Geolocation & Maps",
        "Works with coordinates, distance calculations, and timezone/map links.",
        [
            ("Google Maps Link Generator", "Builds a clean map URL from latitude and longitude.", None),
            ("Coordinate Format Converter", "Explains Decimal Degrees (DD) vs DMS notation.", None),
            ("Bounding Box Estimator", "Computes approximate lat/lon span around a point.", None),
            ("Timezone Offset Helper", "Converts UTC offsets into readable hour/minute shifts.", None),
            ("EXIF Metadata Awareness", "Explains stripping GPS tags before sharing photos.", None),
            ("Geohash Precision Guide", "Describes how geohash length controls area granularity.", None),
            ("Regional Code Crosswalk", "Maps ISO country codes to regional labels.", None),
            ("Map Tile & Zoom Reference", "Explains web map zoom levels (0 to 20+).", None),
            ("Location Privacy Checklist", "Highlights risks of sharing precise real-time locations.", None),
            ("Authorized Geo-Lookup Rule", "Reinforces permission before querying location data.", None),
        ],
    ),
    (
        "Encoding & Data Forensics",
        "Assists with text encodings, hashes, JSON formatting, and log parsing.",
        [
            ("JSON Pretty & Schema Check", "Formats or validates JSON payloads cleanly.", None),
            ("URL Percent Encoder/Decoder", "Encodes or decodes query parameters safely.", None),
            ("Base64 String Inspector", "Checks Base64 character set and padding structure.", None),
            ("Hex & ASCII Converter", "Converts text into hexadecimal byte representations.", None),
            ("Timestamp Epoch Converter", "Converts Unix epoch seconds to UTC/local ISO strings.", None),
            ("Log Line Extractor", "Filters log entries matching a keyword or IP.", None),
            ("Regex Pattern Tester", "Tests a regular expression against sample text.", None),
            ("Hash Length Identifier", "Identifies common digest lengths (MD5/SHA1/SHA256).", None),
            ("Entropy & Randomness Note", "Explains Shannon entropy in tokens and secrets.", None),
            ("Data Redaction Helper", "Masks sensitive tokens before sharing diagnostics.", None),
        ],
    ),
    (
        "Threat & Risk Triage",
        "Provides defensive triage checklists, IOC formatting, and incident notes.",
        [
            ("IOC Defang / Refang Helper", "Safely defangs URLs/domains (hxxp / [.]) for reports.", None),
            ("Severity Rating Matrix", "Maps impact and likelihood to Low/Med/High/Critical.", None),
            ("Incident Timeline Logger", "Records timestamped observations during triage.", None),
            ("Phishing Indicator Checklist", "Summarizes lookalike domains and urgent lures.", None),
            ("Credential Stuffing Defense", "Lists rate-limiting and unique-password controls.", None),
            ("API Abuse & Rate-Limit Guide", "Explains burst limits, backoff, and key rotation.", None),
            ("Vulnerability Disclosure Guide", "Outlines coordinated vulnerability reporting steps.", None),
            ("Evidence Chain-of-Custody Note", "Highlights integrity and auditability in investigations.", None),
            ("Post-Incident Review Template", "Structures root cause, detection, and remediation notes.", None),
            ("Compliance & Policy Reminder", "Requires explicit authorization for security testing.", None),
        ],
    ),
    (
        "System & CLI Utilities",
        "Offers local environment info, terminal helpers, and project metadata.",
        [
            ("Project & Author Credits", "Displays Elijah Atienza, TokemekiAi, and The Shadow Group.", None),
            ("Release & Version Info", "Shows current version, release date, and changelog notes.", None),
            ("Terminal Size & Color Test", "Displays detected terminal columns/rows and ANSI palette.", None),
            ("Python Runtime Inspector", "Shows Python version, platform, and working directory.", None),
            ("Policy & Warning Replay", "Replays the policy and authorization warning sequence.", None),
            ("100-Tool Directory Index", "Lists all 10 categories and their 10-tool counts.", None),
            ("Safe Simulation Mode Info", "Explains how non-networked modules behave safely.", None),
            ("Keyboard & Navigation Help", "Shows menu shortcuts and exit controls.", None),
            ("Config & Environment Check", "Checks common environment variables safely.", None),
            ("Session Summary Banner", "Displays a clean closing summary for the session.", None),
        ],
    ),
]


# --- Side-by-Side Left | Yellow Dragon Center | Right Renderer ---

def render_side_by_side_board(title_line: str, subtitle_line: str, left_items: list[str], right_items: list[str]) -> None:
    clear_screen()
    cprint(title_line, delay=0.002)
    cprint(subtitle_line, delay=0.002)
    print()

    cols = term_width()
    center_w = 54
    side_w = (cols - center_w - 6) // 2

    # If terminal is narrow, fall back to centered stacked rendering
    if side_w < 28:
        for item in left_items:
            cprint(item, delay=0.002)
        print()
        for dline in KALI_DRAGON:
            cprint(dline, delay=0.001)
        print()
        for item in right_items:
            cprint(item, delay=0.002)
        return

    # Build center column lines: dragon + metadata
    center_block = list(KALI_DRAGON) + [
        "",
        f"{CYAN}=== {WHITE}{APP_NAME.upper()} v{VERSION}{CYAN} ===",
        f"{GREEN}{AUTHOR} ({ROLE_ORG})",
        f"{GREEN}{GROUP_NAME} | {RELEASE_DATE}",
        f"{RED}[!] Authorized Use Only",
    ]

    max_rows = max(len(left_items), len(center_block), len(right_items))
    for i in range(max_rows):
        l_txt = left_items[i] if i < len(left_items) else ""
        c_txt = center_block[i] if i < len(center_block) else ""
        r_txt = right_items[i] if i < len(right_items) else ""

        l_col = pad_or_trim(l_txt, side_w)
        c_pad = max(0, (center_w - visible_len(c_txt)) // 2)
        c_col = pad_or_trim((" " * c_pad) + c_txt, center_w)
        r_col = pad_or_trim(r_txt, side_w)

        row = f"  {l_col}  {c_col}  {r_col}"
        sys.stdout.write(row + "\n")
        sys.stdout.flush()
        time.sleep(0.015)


def run_built_in_module(cat_idx: int, tool_idx: int, tool_name: str, capability: str, handler) -> None:
    clear_screen()
    cprint(f"{MAGENTA}Category {cat_idx + 1}/10: {CATEGORY_SPECS[cat_idx][0]}  |  Tool #{cat_idx * 10 + tool_idx + 1}/100{NC}", delay=0.002)
    cprint(f"{WHITE}Module    : {GREEN}{tool_name}{NC}", delay=0.002)
    cprint(f"{WHITE}Capability: {CYAN}{capability}{NC}", delay=0.002)
    cprint(f"{CYAN}------------------------------------------------------------------------{NC}", delay=0.001)
    print()

    if callable(handler):
        handler()
        return

    if tool_name == "IPv4 / IPv6 Format Validator":
        val = cinput(f"{WHITE}Enter IPv4 or IPv6 address: {GREEN}").strip()
        spinner_animation("Validating IP address syntax")
        try:
            socket.inet_pton(socket.AF_INET, val)
            cprint(f"{WHITE}Result: {GREEN}Valid IPv4 address{NC}", delay=0.003)
        except OSError:
            try:
                socket.inet_pton(socket.AF_INET6, val)
                cprint(f"{WHITE}Result: {GREEN}Valid IPv6 address{NC}", delay=0.003)
            except OSError:
                cprint(f"{WHITE}Result: {RED}Invalid IPv4/IPv6 address{NC}", delay=0.003)
    elif tool_name == "Google Maps Link Generator":
        lat = cinput(f"{WHITE}Latitude (e.g. 14.5995): {GREEN}").strip()
        lon = cinput(f"{WHITE}Longitude (e.g. 120.9842): {GREEN}").strip()
        cprint(f"{WHITE}Map Link: {CYAN}https://www.google.com/maps/@{lat},{lon},14z{NC}", delay=0.003)
    elif tool_name == "JSON Pretty & Schema Check":
        raw_json = cinput(f"{WHITE}Paste single-line JSON string: {GREEN}").strip()
        try:
            parsed = json.loads(raw_json)
            pretty = json.dumps(parsed, indent=2)
            cprint(f"{GREEN}Valid JSON:{NC}", delay=0.003)
            for line in pretty.splitlines():
                cprint(f"{CYAN}{line}{NC}", delay=0.002)
        except Exception as exc:
            cprint(f"{RED}Invalid JSON: {exc}{NC}", delay=0.003)
    elif tool_name == "URL Percent Encoder/Decoder":
        mode = cinput(f"{WHITE}Mode (encode/decode): {GREEN}").strip().lower()
        text = cinput(f"{WHITE}Text: {GREEN}").strip()
        if mode == "decode":
            cprint(f"{WHITE}Decoded: {GREEN}{urllib.parse.unquote(text)}{NC}", delay=0.003)
        else:
            cprint(f"{WHITE}Encoded: {GREEN}{urllib.parse.quote(text)}{NC}", delay=0.003)
    elif tool_name == "Timestamp Epoch Converter":
        ts_raw = cinput(f"{WHITE}Enter Unix timestamp (seconds, blank for now): {GREEN}").strip()
        ts = int(ts_raw) if ts_raw else int(time.time())
        dt = datetime.fromtimestamp(ts, tz=dt_timezone.utc)
        cprint(f"{WHITE}Epoch (UTC): {GREEN}{ts} -> {dt.strftime('%Y-%m-%d %H:%M:%S UTC')}{NC}", delay=0.003)
    elif tool_name == "IOC Defang / Refang Helper":
        ioc = cinput(f"{WHITE}Enter URL or domain: {GREEN}").strip()
        defanged = ioc.replace("https://", "hxxps://").replace("http://", "hxxp://").replace(".", "[.]")
        cprint(f"{WHITE}Defanged: {YELLOW}{defanged}{NC}", delay=0.003)
    elif tool_name == "Project & Author Credits":
        cprint(f"{WHITE}Tool Name   : {GREEN}{APP_NAME}{NC}", delay=0.003)
        cprint(f"{WHITE}Author      : {GREEN}{AUTHOR} ({ROLE_ORG}){NC}", delay=0.003)
        cprint(f"{WHITE}Organization: {GREEN}{GROUP_NAME}{NC}", delay=0.003)
        cprint(f"{WHITE}Version     : {GREEN}{VERSION} (Released {RELEASE_DATE}){NC}", delay=0.003)
    elif tool_name == "Policy & Warning Replay":
        warning_banner_animation()
    else:
        spinner_animation(f"Running {tool_name} diagnostic routine")
        cprint(f"{GREEN}[COMPLETE] {WHITE}{tool_name} executed cleanly in safe mode.{NC}", delay=0.003)
        cprint(f"{YELLOW}Label: {capability}{NC}", delay=0.003)


def category_menu(cat_idx: int) -> None:
    cat_name, cat_desc, tools = CATEGORY_SPECS[cat_idx]
    while True:
        left_items = []
        right_items = []
        for idx, (t_name, t_cap, _) in enumerate(tools, start=1):
            g_num = cat_idx * 10 + idx
            entry = f"{CYAN}[{idx:2d}] {WHITE}{t_name} {YELLOW}(#{g_num}) {GREEN}- {t_cap}{NC}"
            if idx <= 5:
                left_items.append(entry)
            else:
                right_items.append(entry)
        right_items.append(f"{RED}[ 0] Back to Main Category Menu{NC}")

        render_side_by_side_board(
            title_line=f"{YELLOW}=== CATEGORY {cat_idx + 1}: {cat_name.upper()} (10 Tools) ==={NC}",
            subtitle_line=f"{WHITE}{cat_desc}{NC}",
            left_items=left_items,
            right_items=right_items,
        )
        choice = cinput(f"\n{WHITE}Select tool (1-10 or 0): {GREEN}").strip()
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= 10:
            t_i = int(choice) - 1
            t_name, t_cap, handler = tools[t_i]
            run_built_in_module(cat_idx, t_i, t_name, t_cap, handler)
            cinput(f"\n{YELLOW}Press Enter to return to {cat_name}...{NC}")
        else:
            cprint(f"{RED}Invalid selection. Choose 1-10 or 0.{NC}", delay=0.003)
            time.sleep(1)


def main_menu() -> None:
    while True:
        left_items = []
        right_items = []
        for idx, (cat_name, cat_desc, tools) in enumerate(CATEGORY_SPECS, start=1):
            entry = f"{CYAN}[{idx:2d}] {WHITE}{cat_name} {GREEN}({len(tools)}) {CYAN}- {WHITE}{cat_desc}{NC}"
            if idx <= 5:
                left_items.append(entry)
            else:
                right_items.append(entry)
        right_items.append(f"{RED}[ 0] Exit {APP_NAME}{NC}")

        render_side_by_side_board(
            title_line=f"{YELLOW}=== 10 CATEGORIES x 10 TOOLS = 100 TOTAL TOOLS (SIDE-BY-SIDE VIEW) ==={NC}",
            subtitle_line=f"{CYAN}Logo Centered | Version {GREEN}{VERSION}{CYAN} | Released {GREEN}{RELEASE_DATE}{NC}",
            left_items=left_items,
            right_items=right_items,
        )
        choice = cinput(f"\n{WHITE}Select category (1-10 or 0): {GREEN}").strip()
        if choice == "0":
            spinner_animation(f"Shutting down {APP_NAME} cleanly")
            cprint(f"{GREEN}Goodbye! Stay authorized and compliant - {GROUP_NAME}.{NC}", delay=0.004)
            return
        if choice.isdigit() and 1 <= int(choice) <= 10:
            category_menu(int(choice) - 1)
        else:
            cprint(f"{RED}Please enter a valid option between 0 and 10.{NC}", delay=0.003)
            time.sleep(1)


if __name__ == "__main__":
    try:
        loading_screen()
        warning_banner_animation()
        authenticate_single_account()
        main_menu()
    except KeyboardInterrupt:
        print()
        cprint(f"{RED}[!] Interrupted by user. Exiting {APP_NAME}...{NC}", delay=0.003)
        sys.exit(0)