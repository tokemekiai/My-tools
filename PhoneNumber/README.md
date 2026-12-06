# <p align="center">

# &#x20; <img src="./assets/banner.png" alt="Phone Info - OSINT \& Lookup CLI Suite Banner" width="100%" />

# </p>

# 

# <h1 align="center">Phone Info — OSINT \& Lookup CLI Suite</h1>

# 

# <p align="center">

# &#x20; <strong>Author:</strong> Elijah Atienza (CEO of TokemekiAi) \&bull;

# &#x20; <strong>Group:</strong> The Shadow Group \&bull;

# &#x20; <strong>Version:</strong> 2.1.0 \&bull;

# &#x20; <strong>Release Date:</strong> 2026-12-06

# </p>

# 

# \---

# 

# \## Overview

# 

# \*\*Phone Info\*\* is an animated terminal-based OSINT and lookup suite featuring a centered yellow ASCII dragon emblem, side-by-side tool panels, loading and policy animations, and \*\*100 categorized tools (10 categories \&times; 10 tools each)\*\*.

# 

# \### Key Highlights

# \- \*\*100 Categorized Modules (`10 × 10`)\*\*: Phone Intelligence, IP \& Network Lookup, Domain \& DNS Recon, Username \& Social OSINT, Web \& HTTP Headers, Email \& Auth Hygiene, Geolocation \& Maps, Encoding \& Data Forensics, Threat \& Risk Triage, and System \& CLI Utilities.

# \- \*\*Side-by-Side Centered UI\*\*: Left and right tool columns flanking the centered yellow dragon banner and project metadata.

# \- \*\*Single-Account Store (`/root/accounts/phoneuser.data`)\*\*: Tracks login attempts and enforces a \*\*2-hour live lock\*\* after \*\*10 failed attempts\*\*, with an owner verification check (`ElijahAtienza`).

# \- \*\*Authorized Use Policy\*\*: Built strictly for authorized security research, diagnostics, and educational workflows.

# 

# \---

# 

# \## Installation \& Prerequisites

# 

# > \*\*Required First Step:\*\* Clone and install dependencies from \*\*`https://github.com/kalilinux175/Tools-installer.git`\*\* first before launching \*\*Phone Info\*\*.

# 

# ```bash

# \# 1. Clone and run the prerequisite installer repository first

# git clone \[https://github.com/kalilinux175/Tools-installer.git](https://github.com/kalilinux175/Tools-installer.git)

# cd Tools-installer

# ls -la

# \# Follow the installer script inside Tools-installer (e.g., chmod +x \*.sh \&\& ./install.sh if present)

# 

# \# 2. Clone your Phone Info repository

# cd ..

# git clone \[https://github.com/](https://github.com/)<YOUR\_GITHUB\_USER>/<YOUR\_REPO>.git

# cd <YOUR\_REPO>

# 

# \# 3. Install Python dependencies

# pip install -r requirements.txt

# \# Or directly:

# pip install requests phonenumbers pillow

# 

# \# 4. Run Phone Info (use sudo if writing directly to /root/accounts/phoneuser.data)

# sudo python3 phone\_info.py

