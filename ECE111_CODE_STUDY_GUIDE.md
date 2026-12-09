# ECE 111 Complete Line-by-Line Code Study Guide — Compshare

**App:** **COMPSHARE** *by MOS technologies inc.*  
**Course:** `ECE 111 – Computer Programming (Object-Oriented Programming)` (`AY 2026–2027`, BS Electronics Engineering `EcE 1A`, 1st Year, 1st Semester)  
**LMS Reference:** USeP Virtual Environment (`https://uve.usep.edu.ph/course/view.php?id=11465`) · Instructor: **Engr. Von Patrick C. Denorte**  
**Application Source Files:** [main.py](src/main.py) (`3,551` lines) · [feed_ui.py](feed_ui.py) (`18` lines) · [requirements.txt](requirements.txt) · [pyproject.toml](pyproject.toml)

> [!IMPORTANT]
> Every single line of **Compshare** (`L1–L3551` of [main.py](src/main.py) and `L1–L18` of [feed_ui.py](feed_ui.py)) is accounted for below in consecutive order with clickable line-range links, plain-English explanations, and exact mappings to your **USeP UVE ECE 111** syllabus topics (`1.1` through `5.2`) — updated to include both the **COMPSHARE by MOS technologies inc.** startup splash/branding and the **live relative timestamp engine (`created_at` + `format_time_ago` + `_tick_post_timestamps`)**.

---

## Part 1 — USeP UVE `ECE 111` Course & Capstone Map

### 1.1 Course Learning Outcomes (`CLO1–CLO3`) in Compshare

| USeP UVE Outcome | Official Syllabus Requirement | How Compshare Demonstrates It |
| :--- | :--- | :--- |
| **`CLO1`** | Design, implement, and test OOP-based programs from lab tasks and specifications. | Built a multi-screen component marketplace using Flet UI Control objects (`ft.Page`, `ft.Stack`, `ft.Container`, `ft.ListView`, `ft.BottomSheet`, `ft.FilePicker`, `ft.SharedPreferences`), `datetime.timezone` / `datetime` objects, Pillow `Image` objects, and `threading.Thread` / `Lock` objects. |
| **`CLO2`** | Independently explore, apply, and document solutions using OOP concepts and language constructs. | Implemented custom UI factory abstractions (`avatar`, `field`, `loading_pill_btn`, `show_sheet`), lexical closures for encapsulated state, dynamic relative time formatting with automatic regex timestamp recovery, PBKDF2 + HMAC account security, and same-origin media caching. |
| **`CLO3`** | Apply appropriate tools, techniques, and structured coding practices to develop functional OOP solutions. | Managed isolated dependencies via `.venv` & [requirements.txt](requirements.txt), deployed on Render with a daemon keep-alive thread, backed up JSON + media to Supabase Cloud Storage, and packaged the branded **Compshare** Android APK. |

### 1.2 Master Mapping Table: USeP UVE Modules I–V → Exact Code Lines

| USeP UVE Module & Subtopic | Core Programming Concepts | Key Line Ranges in [main.py](src/main.py) & [feed_ui.py](feed_ui.py) |
| :--- | :--- | :--- |
| **`1.1` Basics** | Syntax, constants/variables, `print()`, `__name__ == "__main__"` entry point | `L35–L88`, `L131–L145`, `L832–L835`, `L3550–L3551`, [feed_ui.py](feed_ui.py#L13-L18) |
| **`1.2` Data Types** | `str`, `int`, `float`, `bool`, `bytes`, `None`, type hints (`str \| None`, `float \| None`, `tuple[bytes, str]`) | `L90`, `L101`, `L147–L161`, `L171`, `L245`, `L648`, `L660`, `L718–L722` |
| **`1.3` Operators** | Arithmetic (`//`, `*`, `+`, `-`), comparison, logical (`and`, `or`, `not`), `in`, `is`, ternary `a if c else b`, `*` / `**` unpacking | `L84–L88`, `L153–L157`, `L669–L677`, `L692`, `L962`, `L1023`, `L1792`, `L2726–L2730` |
| **`1.4` Data Structures** | `str` slicing/f-strings, `list` & list comprehensions, `dict` (`.get()`, `.setdefault()`), `set` (`.add()`, `.discard()`), `tuple` unpacking | `L147–L161`, `L532–L540`, `L699–L747`, `L839–L862`, `L1313–L1325`, `L1361–L1366`, `L2233`, `L2379–L2390` |
| **`1.5` Control Structures** | `if / elif / else`, `for` loops, nested loops with `break` & `continue`, `while True` sync & async loops | `L50–L70`, `L105–L112`, `L611–L621`, `L670–L682`, `L956–L981`, `L2381–L2390`, `L3497–L3508` |
| **`2.1` Basic Functions** | `def` & `async def`, default args, keyword args, `**kw`, tuple return values, `global` vs local scope | `L104`, `L171`, `L660`, `L750–L751`, `L931–L1024`, `L1429`, `L3537` |
| **`2.2` Advanced Functions** | Nested functions, lexical closures, first-class callbacks (`register_meta_label`), `lambda` expressions (`tag=t`) | `L1037–L1103`, `L1211`, `L1352–L1383`, `L1585–L1601`, `L2244`, `L2405`, `L3479–L3509` |
| **`2.3` Decorators** | Function wrapping (`_wrapped_click` wrapping `on_click` to add double-click lock, async detection & error recovery) | `L1027–L1103` (specifically `_wrapped_click` at `L1072–L1082`) |
| **`3.1` OOP Fundamentals** | Classes, object instantiation (`datetime.timezone`, `ft.Stack`, `ft.Container`, `threading.Thread`), attributes, method calls | `L108`, `L119–L124`, `L145`, `L645`, `L678–L682`, `L983–L994`, `L1430–L1456`, `L3402–L3477` |
| **`3.2` Inheritance** | Flet widget class hierarchy (`Control` → `Stack`, `Container`, `Row`, `Column`, `Image`; `Service` → `FilePicker`, `SharedPreferences`; `Exception` subclasses) | `L21`, `L64`, `L164–L168`, `L665`, `L1038`, `L1453–L1454`, `L1649–L1658`, `L1785–L1796` |
| **`3.3` Polymorphism** | Runtime type polymorphism & duck typing (`show_sheet` accepting `ft.Control` or `str`; `ft.Image.src` accepting `bytes` or `str`; `isinstance(raw_ts, (int, float))`) | `L718`, `L950–L953`, `L1076–L1079`, `L1769–L1775`, `L2660–L2666`, `L2903–L2907` |
| **`3.4` Encapsulation** | Private `_`-prefixed module helpers & locks (`_STORE_LOCK`, `_infer_media_timestamp`, `_hash_password`) + closure-hidden mutable state (`busy`, `profile`, `live_meta_labels`) | `L104`, `L159–L164`, `L227–L317`, `L464–L747`, `L1035`, `L1441–L1450`, `L2233` |
| **`3.5` Abstraction** | High-level interfaces hiding complex pipelines (`format_time_ago`, `format_post_meta`, `store_image_bytes`, `resolve_media_src`, `avatar`, `field`, `loading_pill_btn`, `show_sheet`) | `L171–L224`, `L320–L342`, `L415–L452`, `L660–L692`, `L940–L1103`, `L1766–L1797` |
| **`4.1` Exception Handling** | `try / except / finally`, multi-exception tuple `except (TypeError, ValueError):`, specific `ImportError` / `OSError`, cleanup guarantees | `L19–L33`, `L60–L70`, `L92–L95`, `L556–L642`, `L653–L656`, `L663–L666`, `L3504–L3507`, `L3512–L3534` |
| **`4.2` File Handling** | Context managers `with open(..., "rb" / "wb" / "r", encoding="utf-8") as f:` for safe binary & UTF-8 text I/O | `L292`, `L338–L339`, `L361–L362`, `L402–L403`, `L445–L446`, `L557–L558`, `L758–L759`, `L783–L784`, `L1571–L1572` |
| **`4.3` Advanced File Ops** | `os.walk` recursive staging, `json.load` / `json.dumps`, atomic `.tmp` write + `os.replace`, `io.BytesIO` binary streams, `shutil.copyfile` | `L41`, `L50–L70`, `L175`, `L193–L195`, `L515`, `L555–L559`, `L638–L642`, `L863` |
| **`5.1` Modules & Packages** | Standard library imports (`datetime`, `asyncio`, `re`, `hashlib`, `hmac`, etc.), `import ... as ...` aliasing, `sys.path` resolution | `L1–L34`, [feed_ui.py](feed_ui.py#L1-L11) |
| **`5.2` Virtual Env & Packages** | `.venv`, `pip` / `uv`, external libraries (`flet`, `supabase`, `Pillow`) | [requirements.txt](requirements.txt), [pyproject.toml](pyproject.toml) |

### 1.3 System Architecture Flowchart

```mermaid
flowchart LR
    Launcher["feed_ui.py / run_server() (Mod 5.1, 1.1)"] --> Main["async def main(page) + Compshare Splash (Mod 2.1, 3.1)"]
    KeepAlive["start_keep_alive() Daemon Thread (Mod 1.5, 3.1)"] --> Render["Render Web Host"]
    Main --> Factories["UI Factories: avatar, field, loading_pill_btn, show_sheet (Mod 2.2, 2.3, 3.3, 3.5)"]
    Main --> TimeEngine["Live Timestamp Engine: format_time_ago + _tick_post_timestamps (Mod 1.3, 1.5, 5.1)"]
    Main --> Media["Pillow + Same-Origin Media Engine (Mod 3.5, 4.2, 4.3)"]
    Main --> Auth["PBKDF2 + HMAC Gmail Accounts & SharedPreferences (Mod 3.4, 5.1)"]
    Media --> Storage["Local JSON / uploads + Supabase Cloud Storage (Mod 4.1, 4.2, 4.3)"]
    Auth --> Storage
    TimeEngine --> Storage
```

---

## Part 2 — Complete Line-by-Line Walkthrough of [main.py](src/main.py) (`L1–L3551`)

---

### Section 1: Standard Library & Optional Third-Party Imports ([main.py](src/main.py#L1-L34))
**ECE 111 Topics:** `5.1: Modules and Packages`, `5.2: Virtual Environments and Package Managers`, `4.1: Exception Handling`, `1.2: Data Types (None)`

- **`L1`** (`import asyncio`): Imports Python's asynchronous event-loop module so UI coroutines (`async def`), splash/timestamp timers (`asyncio.sleep`), and worker-thread offloading (`asyncio.to_thread`) run without freezing the screen (`5.1`).
- **`L2`** (`import datetime`): Imports date, time, `timedelta`, and `timezone` classes so older posts display accurate Philippine Standard Time (`UTC+8`) calendar dates (`3.1`, `5.1`).
- **`L3`** (`import hashlib`): Imports cryptographic hashing algorithms (`SHA-256` for media/URL fingerprints, `PBKDF2-HMAC-SHA256` for passwords, and `MD5` for Gravatar URLs) (`5.1`).
- **`L4`** (`import hmac`): Imports Keyed-Hashing for Message Authentication so saved login session tokens cannot be forged (`5.1`).
- **`L5`** (`import io`): Imports in-memory binary streams (`io.BytesIO`) to treat raw `bytes` in RAM like an open image file (`4.3`, `5.1`).
- **`L6`** (`import json`): Imports JSON serialization/deserialization to convert Python dictionaries/lists into `.json` files and cloud payloads (`4.3`, `5.1`).
- **`L7`** (`import mimetypes`): Guesses standard HTTP MIME types (`"image/jpeg"`, `"image/png"`) from filenames (`5.1`).
- **`L8`** (`import os`): Provides path utilities (`os.path`), recursive folder traversal (`os.walk`), directory creation (`os.makedirs`), atomic file replacement (`os.replace`), and environment variables (`os.environ`) (`4.3`, `5.1`).
- **`L9`** (`import re`): Imports regular expressions for sanitizing filenames, validating `@gmail.com` addresses, and recovering 10-digit Unix timestamps from legacy uploaded image filenames (`5.1`).
- **`L10`** (`import secrets`): Generates cryptographically strong random hex salts (`secrets.token_hex(16)`) (`5.1`).
- **`L11`** (`import shutil`): Copies bundled **Compshare** branding icons, web manifest, and `.apk` files into the served assets directory (`4.3`, `5.1`).
- **`L12`** (`import threading`): Enables background `Thread` execution (Render keep-alive & cloud saves) and `Lock` mutual exclusion (`3.1`, `5.1`).
- **`L13`** (`import time`): Provides Unix epoch timestamps (`time.time()`) for `created_at` / `updated_at` and sleep intervals (`time.sleep()`) (`5.1`).
- **`L14`** (`import urllib.parse`): Parses URLs and URL-encodes Google Maps search strings (`5.1`).
- **`L15`** (`import urllib.request`): Performs HTTP `GET` requests for keep-alive pings, external image caching, and Supabase public URL fallback (`5.1`).
- **`L16`** (`import uuid`): Generates unique hexadecimal IDs (`uuid.uuid4().hex`) (`5.1`).
- **`L17`** (`import flet as ft`): Imports the external **Flet** GUI framework (`5.2`) aliased as `ft` (`5.1`).
- **`L18`**: Blank separator line (`1.1`).
- **`L19–L24`** (`try: from PIL import Image as PilImage, ImageOps as PilImageOps` / `except ImportError:`): Safely imports **Pillow** (`5.1`, `5.2`); if missing, `except ImportError` (`4.1`, `3.2`) sets `PilImage = None` and `PilImageOps = None` (`1.2`) so the app degrades gracefully.
- **`L25–L29`** (`try: from flet.auth.providers import GoogleOAuthProvider` / `except ImportError:`): Safely imports `GoogleOAuthProvider`, defaulting to `None` (`4.1`).
- **`L30–L34`** (`try: from supabase import create_client` / `except ImportError:`): Safely imports Supabase's `create_client`, defaulting to `None` (`4.1`, `5.2`).

---

### Section 2: Environment Config, Recursive Compshare Asset Staging & Supabase Client ([main.py](src/main.py#L35-L96))
**ECE 111 Topics:** `1.1: Basics`, `1.2: Data Types`, `1.3: Operators`, `1.4: Data Structures`, `1.5: Control Structures (nested for loops)`, `3.1: OOP`, `4.1: Exception Handling`, `4.3: Advanced File Operations (os.walk + shutil.copyfile)`

- **`L35`** (`SECRET_KEY = os.environ.setdefault(...)`): Reads or sets `FLET_SECRET_KEY` in `os.environ` (`1.4`) for signed Flet upload URLs and HMAC session tokens.
- **`L36–L37`**: Blank separator lines.
- **`L38–L44`** (`BASE_DIR`, `TEMP_UPLOAD_FOLDER`, `ASSETS_SRC_FOLDER`, `os.makedirs(..., exist_ok=True)`, `LOCAL_POSTS_FILE`, `LOCAL_ACCOUNTS_FILE`, `LOCAL_NOTIFS_FILE`): Computes project paths from `__file__` (`1.1`, `4.3`), ensures `src/uploads` exists (`L41`), and defines local JSON backup filenames.
- **`L45–L46`**: Blank separator lines.
- **`L47–L49`** (`BUNDLED_APK_SRC`, `BUNDLED_APK_DST`, `LEGACY_APK_DST`): Defines paths for the bundled `compshare.apk` in `src/assets/` and its public destinations (`/compshare.apk` and backward-compatible `/component-locator.apk`) in `src/uploads/`.
- **`L50–L70`** (Recursive **Compshare** Branding & APK Asset Staging):
  - **`L50–L51`**: Checks `os.path.isdir(ASSETS_SRC_FOLDER)` (`1.5`) and traverses every subfolder with `for _root, _, _files in os.walk(ASSETS_SRC_FOLDER):` (`1.4` tuple unpacking, `4.3`).
  - **`L52–L58`**: Computes the relative directory `_rel`, selects `TEMP_UPLOAD_FOLDER` or `os.path.join(TEMP_UPLOAD_FOLDER, _rel)` using a ternary expression (`1.3`), and creates target subdirectories (`icons/`).
  - **`L59–L65`**: Inner `for _fn in _files:` loop (`1.5`) copying `favicon.png`, `manifest.json`, `compshare_logo.png`, `icon.png`, `icon.ico`, `icons/loading-animation.png`, `icons/icon-*.png`, and `compshare.apk` into `TEMP_UPLOAD_FOLDER` inside `try/except OSError: pass` (`4.1`, `4.3`) so Flet Web automatically serves the **Compshare** favicon, PWA icons, and boot screen!
  - **`L66–L70`**: Also copies `compshare.apk` to `LEGACY_APK_DST` so older APK links still download the newest **Compshare v1.5** release.
- **`L71`**: Blank separator line.
- **`L72–L80`** (`SUPABASE_URL` through `REMOTE_NOTIFS_SNAPSHOT_DIR`): Reads Supabase URL/key env vars and defines remote bucket (`"uploads"`) and JSON state/snapshot object names (`1.1`, `1.4`).
- **`L81`**: Blank separator line.
- **`L82–L88`** (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `PUBLIC_APP_URL`): Reads OAuth env vars and chains `or` (`1.3`) to select the active public app URL.
- **`L89`**: Blank separator line.
- **`L90–L95`** (`supabase = None` + `if create_client and SUPABASE_URL and SUPABASE_KEY:`): Instantiates the Supabase client object (`3.1`) inside `try/except Exception as ex:` (`4.1`).

---

### Section 3: Render Keep-Alive Background Daemon Thread ([main.py](src/main.py#L98-L129))
**ECE 111 Topics:** `1.2: Data Types`, `1.5: Control Structures (while True)`, `2.1: Basic Functions`, `3.1: OOP (Thread & Request)`, `3.4: Encapsulation`, `4.1–4.2: Exception & Context Managers`

- **`L98–L101`** (`KEEP_ALIVE_URL`, `KEEP_ALIVE_INTERVAL`): Picks the target self-ping URL (`or`, `1.3`) and casts the ping interval to `int` (`600` seconds = 10 minutes, `1.2`).
- **`L104–L112`** (`def _keep_alive_loop(url: str, interval: int):`): Private daemon worker (`3.4`) running `while True:` (`1.5`), sleeping `interval` seconds (`L106`), and sending an HTTP `urllib.request.Request` (`3.1`) inside `with urllib.request.urlopen(req, timeout=30) as resp:` (`4.2`) and `try/except Exception as ex:` (`4.1`) so Render's free tier stays awake 24/7.
- **`L115–L128`** (`def start_keep_alive():`): Early-returns if `not KEEP_ALIVE_URL` (`L116–L118`), otherwise instantiates and `.start()`s a background `threading.Thread(..., daemon=True, name="keep-alive")` (`3.1`, `2.2`).

---

### Section 4: UI Theme Constants, Global State Structures, Thread Locks & `_attach_service` ([main.py](src/main.py#L131-L169))
**ECE 111 Topics:** `1.1–1.4: Constants, Types, Operators & Collections`, `3.1–3.4: OOP, Inheritance & Encapsulation`

- **`L131–L145`** (`ACCENT = "#FF4D5E"` through `CENTER = ft.Alignment(0, 0)`): Dark-theme hex color constants (`1.1`, `1.2`) and reusable centered `ft.Alignment(0, 0)` object (`3.1`).
- **`L147–L158`** (`POSTS: list[dict]`, `ACCOUNTS: dict[str, dict]`, `NOTIFICATIONS: list[dict]`, `CLOUD_SYNC_STATE`): Global in-memory collections (`1.4`) typed with Python annotations (`1.2`).
- **`L159–L161`** (`_STORE_LOCK`, `_MEDIA_LOCK`, `_MEDIA_CACHE`): Private `threading.Lock()` mutexes (`3.1`, `3.4`) and same-origin media cache `dict`.
- **`L164–L168`** (`def _attach_service(page: ft.Page, svc) -> None:`): Uses `getattr` / `hasattr` reflection (`3.1`) and `not in` (`1.3`) to register `ft.Service` subclasses (`3.2: Inheritance`) cleanly on `page.services`.

---

### Section 5: Pillow Image Processing Abstractions ([main.py](src/main.py#L171-L225))
**ECE 111 Topics:** `1.2–1.5`, `2.1`, `3.1`, `3.5: Abstraction`, `4.1–4.3: Exceptions, Context Managers & BytesIO`

- **`L171–L198`** (`auto_crop_avatar_bytes`): Opens raw image `bytes` via `io.BytesIO` (`4.3`) inside `with PilImage.open(...) as im:` (`4.2`), fixes phone camera EXIF rotation (`PilImageOps.exif_transpose`, `L176`), composites transparent PNGs onto a dark RGB canvas (`L177–L185`), center-crops to a crisp `256×256` `1:1` square using `LANCZOS` resampling (`centering=(0.5, 0.42)`, `L187–L192`), encodes optimized JPEG bytes into `BytesIO` (`L193–L195`), and falls back safely on any `Exception` (`L196–L198`, `4.1`).
- **`L201–L224`** (`normalize_post_image_bytes`): Skips `.svg` / `.gif` (`L206–L207`), fixes EXIF rotation (`L210`), downscales images larger than `1280px` via `im.thumbnail((1280, 1280), LANCZOS)` (`L211–L212`), preserves alpha channels as optimized `.png` (`L213–L217`) or compresses photos as `quality=86` `.jpg` (`L218–L222`), with `except Exception:` fallback (`L223–L224`).

---

### Section 6: Same-Origin Media Cache & Cloud Backup Engine ([main.py](src/main.py#L227-L462))
**ECE 111 Topics:** `1.3–1.5`, `2.1`, `3.1`, `3.4: Encapsulation`, `3.5: Abstraction`, `4.1–4.3`, `5.1`

- **`L227–L242`** (`_guess_ext`): Extracts lowercase URL file extensions (`set` lookup `{".jpg", ".png", ...}`, `1.4`) or maps HTTP `Content-Type` strings via `mapping.get(ct, ".jpg")`.
- **`L245–L276`** (`_download_storage_bytes`): Downloads a file from Supabase Storage via the SDK (`L249–L254`), falling back to a cache-busted public HTTP URL with `"User-Agent": "Compshare/1.5"` (`L256–L274`).
- **`L279–L305`** (`_upload_media_to_supabase_sync`): Iterates across 4 MIME/upsert option dicts (`1.5`), reading `with open(local_path, "rb") as f:` (`4.2`) and uploading to Supabase Storage.
- **`L308–L317`** (`_upload_media_to_supabase_async`): Wraps `_upload_media_to_supabase_sync` in a background daemon `threading.Thread` (`3.1`).
- **`L320–L342`** (`store_image_bytes`): High-level abstraction (`3.5`) that crops/normalizes raw image bytes, computes a 12-char SHA-256 hash (`L334`), names the file `pfp_<unix_ts>_<hash>.jpg` or `media_<unix_ts>_<hash>.jpg` (`L336` — embedding the exact Unix upload timestamp!), writes to `TEMP_UPLOAD_FOLDER`, updates `_MEDIA_CACHE`, uploads to Supabase, and returns `(f"/{storage_key}", processed_bytes)`.
- **`L345–L412`** (`cache_external_image`): Rehydrates Supabase public URLs (`L350–L366`), deduplicates external URLs by 16-char SHA-256 hash under `with _MEDIA_LOCK:` (`L368–L374`), fetches remote images (`10 MB` cap, rejecting `text/html`), auto-crops if `is_avatar=True`, saves locally, and backs up asynchronously to Supabase.
- **`L415–L452`** (`resolve_media_src`): Resolves any external URL or local `/media_...` key into a guaranteed same-origin path, automatically restoring missing files from Supabase after a Render container restart (`L441–L450`).
- **`L455–L461`** (`fetch_gravatar_avatar`): Computes the MD5 digest of a user's Gmail (`hashlib.md5`) and caches their `256px` Gravatar image if one exists.

---

### Section 7: Account Cryptography, Session Tokens & Gmail Validation ([main.py](src/main.py#L464-L495))
**ECE 111 Topics:** `1.2–1.4`, `2.1`, `3.4: Encapsulation`, `5.1: Standard Library (secrets, hashlib, hmac, re)`

- **`L464–L469`** (`_hash_password`): Generates/reuses a 16-byte random hex salt (`secrets.token_hex(16)`) and hashes the password with `120,000` rounds of `PBKDF2-HMAC-SHA256` (`hashlib.pbkdf2_hmac`), returning `(salt_hex, dk.hex())`.
- **`L472–L477`** (`_make_session_token`): Signs normalized Gmail strings with `HMAC-SHA256` using `SECRET_KEY`, returning `"email|signature"`.
- **`L480–L489`** (`_verify_session_token`): Splits `"email|signature"` via `token.rsplit("|", 1)` and verifies integrity in constant time via `hmac.compare_digest(sig, expected)`.
- **`L492–L494`** (`_is_valid_gmail`): Regex validation (`re.match`) accepting `@gmail.com` and `@googlemail.com`.

---

### Section 8: Cloud JSON Persistence & Dynamic Relative Timestamp Engine ([main.py](src/main.py#L497-L928))
**ECE 111 Topics:** `1.2–1.5: Numeric Types, Floor Division //, Dict/List Comprehensions & Control Flow`, `2.1: Global Scope & Functions`, `3.1: OOP (timezone & datetime objects)`, `3.4–3.5: Encapsulation & Abstraction`, `4.1–4.3: Exceptions, Atomic File Ops & JSON`, `5.1: datetime & re`

#### 8A. `_pick_newer_state`, `_download_json_from_supabase` & `_upload_json_to_supabase` ([main.py](src/main.py#L497-L643))
- **`L497–L504`** (`_pick_newer_state`): Compares two JSON state dicts by `"updated_at"` timestamps so newer data always wins.
- **`L507–L548`** (`_download_json_from_supabase`): Downloads and `json.loads(...)` parses primary `.json` state, `.jpg`-aliased fallback, and the newest snapshot in `snap_dir` (sorted via list comprehension, `L532–L540`), returning the freshest state.
- **`L551–L642`** (`_upload_json_to_supabase`): Serializes writes with `with _STORE_LOCK:` (`L554`), performs an atomic `.tmp` write + `os.replace(tmp_local, local_file)` on local disk (`L555–L561`, `4.3`), tries 5 Supabase upload/update strategies (`L575–L622`), updates `CLOUD_SYNC_STATE` (`L623–L636`), and deletes temporary staging files inside `finally:` (`L637–L642`, `4.1`).

#### 8B. Live Relative Timestamp Engine — `PH_TZ`, `_infer_media_timestamp`, `format_time_ago` & `format_post_meta` ([main.py](src/main.py#L645-L693))
> [!NOTE]
> **Why Posts No Longer Stay Stuck on `"Just now"`:** Instead of relying on a static text string written once at post creation, every post, comment, and notification now stores a numeric Unix epoch timestamp (`"created_at": time.time()`) and computes its human-readable elapsed age dynamically whenever rendered or ticked!

- **`L645`** (`PH_TZ = datetime.timezone(datetime.timedelta(hours=8))`): Instantiates `timedelta(hours=8)` and `timezone(...)` objects (`3.1`, `5.1`) representing Philippine Standard Time (`UTC+8`) so calendar dates render accurately even when hosted on a `UTC` cloud server like Render.
- **`L648–L657`** (`_infer_media_timestamp(src: str | None) -> float | None`): Private timestamp recovery helper (`3.4`). Uses `re.search(r"_(1\d{9})_", src)` (`5.1`) to extract the 10-digit Unix timestamp embedded inside uploaded filenames (e.g., `/media_1796704208_490aafc03dc3.png` → `1796704208.0`), wrapped in `try/except ValueError` (`4.1`), so posts created *before* this update automatically recover their real upload time!
- **`L660–L682`** (`format_time_ago(created_at, fallback: str = "Just now") -> str`):
  - **`L661–L668`**: Validates `created_at`, converting to `float(created_at)` (`1.2`) inside `try / except (TypeError, ValueError):` (catching a tuple of exception classes, `3.2`, `4.1`) and rejecting non-positive values (`ts <= 0`).
  - **`L669`**: Computes elapsed seconds `elapsed = max(0.0, time.time() - ts)` (`1.3` subtraction, clamped at `0.0` against slight clock skew).
  - **`L670–L677`**: Multi-branch `if` ladder (`1.5`) using integer floor division `//` (`1.3`) and `int(...)` casting (`1.2`):
    - `< 60` sec → `"Just now"`
    - `< 3600` sec → `f"{int(elapsed // 60)}m ago"` (e.g., `"3m ago"`)
    - `< 86400` sec → `f"{int(elapsed // 3600)}h ago"` (e.g., `"2h ago"`)
    - `< 604800` sec (under 7 days) → `f"{int(elapsed // 86400)}d ago"` (e.g., `"4d ago"`)
  - **`L678–L682`**: For posts 7+ days old, converts `ts` into a timezone-aware `datetime` object `dt = datetime.datetime.fromtimestamp(ts, tz=PH_TZ)` (`3.1`), compares `dt.year == now_dt.year`, and returns `"Dec 8"` (same year) or `"Dec 8, 2025"` (previous year).
- **`L685–L692`** (`format_post_meta(post: dict) -> str`): Abstraction (`3.5`) combining `format_time_ago(post.get("created_at"))` with the post's `location` (recovering legacy location after `"·"` if needed, `L687–L690`) via ternary `f"{ago} · {place}" if place else ago` (`1.3`).

#### 8C. `_normalize_posts`, `load_initial_state`, Async Savers & `lookup_author_avatar` ([main.py](src/main.py#L695-L928))
- **`L695–L747`** (`_normalize_posts`): Sanitizes every loaded post dictionary (`1.4`, `1.5`):
  - **`L708–L709`**: Extracts and preserves `item["location"]` from legacy `"Just now · <place>"` strings before `meta` is recomputed.
  - **`L717–L723`**: Validates `item.get("created_at")` via polymorphic tuple check `isinstance(raw_ts, (int, float))` (`3.3`); if missing on an older post, calls `_infer_media_timestamp(item.get("image_src"))` or stamps `time.time()`, then computes `item["meta"] = format_post_meta(item)`.
  - **`L734–L744`**: Normalizes each comment `c`, backfilling missing `c["created_at"]` from `item["created_at"]` and formatting `c["meta"] = format_time_ago(...)`.
- **`L750–L835`** (`load_initial_state`):
  - Uses `global POSTS, ACCOUNTS, NOTIFICATIONS` (`2.1`).
  - Restores `ACCOUNTS` (`L753–L776`), `POSTS` (`L778–L800`), and `NOTIFICATIONS` (`L802–L825`) from Supabase Storage with local UTF-8 JSON fallback (`4.2`, `4.3`).
  - **`L793–L796` & `L819–L830`**: Detects whether any legacy post (`posts_backfilled` via `any(...)` generator expression, `2.2`) or notification (`notifs_backfilled`) lacked `"created_at"`, and immediately persists the backfilled timestamps once (`save_posts_async()`, `save_notifications_async()`) so recovered timestamps remain permanently pinned in Supabase!
- **`L838–L868`** (`save_posts_async`): Snapshots `POSTS` (now persisting `"created_at": float(p.get("created_at") or time.time())` and `"meta": format_post_meta(p)` at `L847–L848`) to UTF-8 JSON bytes and uploads on a daemon `threading.Thread` (`3.1`).
- **`L871–L904`** (`save_accounts_async` & `save_notifications_async`): Background cloud/local JSON savers for `ACCOUNTS` and `NOTIFICATIONS[:50]`.
- **`L907`** (`load_initial_state()`): Module-startup restoration call (`1.1`).
- **`L910–L928`** (`lookup_author_avatar`): 3-tier profile picture resolver checking `ACCOUNTS[email]`, direct item `avatar`, or matching username in `ACCOUNTS.values()`.

---

### Section 9: Reusable UI Factory Functions & Decorator/Wrapper Pattern ([main.py](src/main.py#L931-L1177))
**ECE 111 Topics:** `1.3: Operators (**kw, //)`, `1.5: Control Structures`, `2.1: Basic Functions`, `2.2: Nested Functions & Lexical Closures`, `2.3: Decorators (Function Wrapping)`, `3.1–3.5: OOP, Inheritance, Polymorphism, Encapsulation & Abstraction`

- **`L931–L937`** (`pad` & `border_all`): Concise factories (`2.1`, `3.5`) instantiating `ft.Padding` and `ft.Border` / `ft.BorderSide` objects (`3.1`).
- **`L940–L994`** (`avatar`): Polymorphic profile badge factory (`3.3`, `3.5`) resolving `str` image paths via `resolve_media_src(..., is_avatar=True)` while passing raw `bytes` straight through (`L950–L953`), branching (`L956–L981`, `1.5`) across `ft.Image`, uppercase first-initial `ft.Text(name.strip()[0].upper())`, or fallback `ft.Icon`, and wrapping inside a circular anti-aliased `ft.Container` (`border_radius=size // 2`, `3.1`).
- **`L997–L1024`** (`field`): Dark-surface `ft.TextField` factory forwarding arbitrary extra keyword options via `**kw` (`1.3`, `2.1`, `3.5`).
- **`L1027–L1103`** (`loading_pill_btn`):
  - **`L1035`** (`busy = {"active": False}`): Closure-encapsulated dictionary (`2.2`, `3.4`) preventing double-clicks.
  - **`L1037–L1070`** (`_build_idle_row`, `_build_busy_row`): Nested builders (`2.2`) swapping static button content with an animated `ft.ProgressRing`.
  - **`L1072–L1082`** (`async def _wrapped_click(e)`): **Decorator-style function wrapper (`2.3`)** guarding `if busy["active"]: return`, polymorphically awaiting coroutines (`asyncio.iscoroutinefunction(on_click)`) or calling regular functions (`3.3`), and catching exceptions (`4.1`) to reset `set_loading(False)`.
  - **`L1084–L1103`** (`btn`, `set_loading`, `return btn, set_loading`): Instantiates the pill `ft.Container` and returns `(btn, set_loading)` (`1.4`).
- **`L1106–L1133`** (`build_header`): Top search bar + clickable user avatar `ft.Row`.
- **`L1136–L1176`** (`build_nav` & nested `nav_icon`): Bottom 5-action navigation bar (`Home`, `Search`, floating `+` `Create`, `Notifications`, `Account`).

---

### Section 10: Post Card Component, Live Meta Registration & Closure State ([main.py](src/main.py#L1179-L1427))
**ECE 111 Topics:** `1.3–1.5`, `2.2: First-Class Callbacks, Lambdas & Closures`, `3.1: OOP`, `3.4: Encapsulation`

- **`L1179–L1188`** (`def build_post(..., register_meta_label=None):`): Accepts a `post` dict, session `liked_ids: set[str]`, 5 user-interaction callbacks, and the first-class callback `register_meta_label` (`2.2`) for live timestamp ticking!
- **`L1189–L1210`**: Initializes `pid`, resolves `author_pic`, checks `has_gmail`, and builds `name_row` with verified Gmail icon (`VERIFIED_ROUNDED`) and optional lime badge.
- **`L1211–L1215`** (Dynamic Post Timestamp & Live Ticker Registration):
  - **`L1211`**: Inline `lambda` for author profile tap (`2.2`).
  - **`L1212`**: Recomputes `post["meta"] = format_post_meta(post)` dynamically from `post["created_at"]` right as the card is built (so returning to the feed always shows current elapsed time like `"4m ago · Davao City"` instead of stale `"Just now"`!).
  - **`L1213–L1215`**: Instantiates `meta_label = ft.Text(post["meta"], size=13, color=MUTED)` (`3.1`) and passes `(meta_label, post)` to `register_meta_label(meta_label, post)` (`2.2`) so the 30-second live background clock can update this exact `ft.Text` widget in place!
- **`L1217–L1260`** (`header`): Renders clickable author `avatar(...)`, `name_row` + `meta_label` column, and `MORE_HORIZ` options button.
- **`L1262–L1311`** (`image_block`): Renders rounded `210px` `ft.Image` with broken-image `error_content`, or a `170px` `MEMORY` microchip placeholder container.
- **`L1313–L1347`** (`labels` & `details`): List comprehension (`1.4`) rendering component tag chips alongside description and bold `₱` price.
- **`L1349–L1374`** (`refresh_like` & `toggle_like` closures): Mutates `liked_ids` (`set.add` / `set.discard`, `1.4`) and calls targeted `like_btn.update()` & `like_count.update()` (`3.1`).
- **`L1376–L1427`** (`refresh_comments`, `comments`, `map_btn`, `actions`): Wires live comment count closure, Map button, and bottom action row, returning the post card `ft.Column`.

---

### Section 11: `main(page)` Setup — Compshare Window Config, Session State, Photo Picker, OAuth & `show_sheet` ([main.py](src/main.py#L1429-L1797))
**ECE 111 Topics:** `1.4`, `2.1–2.2: Async Coroutines & Closure Factories`, `3.1–3.5: OOP Pillars`, `4.1–4.2: Exception & File Handling`

- **`L1429–L1439`** (`async def main(page: ft.Page):`): Configures `page.title = "Compshare"`, dark theme, `390×844` window dimensions, and sets the Windows desktop taskbar/window icon `page.window.icon = os.path.join(ASSETS_SRC_FOLDER, "icon.ico")` inside `try/except Exception: pass` (`3.1`, `4.1`).
- **`L1441–L1456`**: Per-user session state (`profile` dict, `liked_ids` set, `search_query` dict, `search_ref`, `ft.SharedPreferences` service, and `header_avatar_slot`) (`1.4`, `3.4`).
- **`L1458–L1529`**: Account & session synchronization closures (`open_account_entry`, `refresh_header_identity`, `sync_profile_to_account`, `persist_client_session`, `apply_account_to_session`, `reset_to_guest_session`).
- **`L1532–L1715`**: Non-blocking device photo upload & Pillow background processing pipeline (`post_upload_cb`, `avatar_upload_cb`, `_process_raw_photo_async` using `asyncio.to_thread`, `_finish_upload_from_disk`, higher-order closure factory `_make_upload_progress_handler`, `_handle_picked_files`, `post_picker` & `avatar_picker` `ft.FilePicker` services, and `make_photo_picker_button` with `ft.PickFiles`).
- **`L1718–L1756`** (`on_oauth_login`): Google OAuth callback caching Google profile photos and syncing `ACCOUNTS[email]`.
- **`L1758–L1764`** (`broadcast_sync`): Saves posts & notifications asynchronously and broadcasts `"feed_updated"` via `page.pubsub.send_others(...)`.
- **`L1766–L1797`** (`show_sheet`): Subtype-polymorphic (`3.3`) `ft.BottomSheet` helper accepting either a `str` title or any `ft.Control` widget (`isinstance(title_ctrl, ft.Control)`), unpacking `[header, *body_controls]` (`1.3`).

---

### Section 12: Likes, Public Profiles, Timestamped Comments, Maps & Post Ownership ([main.py](src/main.py#L1799-L2232))
**ECE 111 Topics:** `1.3–1.5`, `2.2: Closures & Lambdas`, `3.1: OOP`, `3.4: Encapsulation & Access Control`

- **`L1799–L1824`** (`handle_like_changed`): Persists `liked_ids` and records a personal `"like"` notification stamped with `"created_at": time.time()` (`L1821`) when liking another user's post.
- **`L1827–L1943`** (`open_user_public_profile`): Displays any seller's avatar, verified badge, `"Compshare member"` bio fallback (`L1836`), computed `Posts / Likes / Comments` stats (`sum(...)` generators, `L1918–L1920`), and `"View <user>'s Posts"` filter button.
- **`L1945–L2084`** (`open_comments`):
  - **`L1952–L2015`** (`render_comments`): Renders every comment's live elapsed age via `format_time_ago(c.get("created_at"), c.get("meta", "Just now"))` (`L1999–L2006`) so comment timestamps also progress smoothly (`Just now` → `5m ago` → `2h ago`)!
  - **`L2024–L2068`** (`add_comment`): Appends new comment dicts stamped with `"created_at": time.time()` (`L2033`), creates a personal `"comment"` notification stamped with `"created_at": time.time()` (`L2052`), updates the post card's counter via `refresh_post_count()`, and broadcasts sync.
- **`L2086–L2142`** (`extract_location` & `open_map`): Parses component location and opens `"Component Location"` with a URL-encoded `"Open in Google Maps"` button.
- **`L2144–L2231`** (`open_more` & `delete_post`): Enforces account ownership (`can_delete`) before allowing post deletion (`3.4`).

---

### Section 13: Live-Ticking Feed Engine, Search Sheet & Timestamped 2-Tab Notifications ([main.py](src/main.py#L2233-L2602))
**ECE 111 Topics:** `1.3–1.5`, `2.2: Callbacks & Lambda Default-Arg Capture`, `3.1: OOP`

- **`L2233`** (`live_meta_labels: list[tuple[ft.Text, dict]] = []`): Per-session list of `(ft.Text, post_dict)` tuples (`1.2`, `1.4`, `3.4`) tracking visible timestamp labels on screen.
- **`L2235–L2245`** (`make_post`): Binds `build_post` with `register_meta_label=lambda ctrl, item: live_meta_labels.append((ctrl, item))` (`2.2`).
- **`L2247–L2262`** (`feed` & `matches`): Scrolling `ft.ListView` + search predicate matching `username`, `description`, `location`, `format_post_meta(post)`, and `labels` (`any(...)`).
- **`L2264–L2305`** (`render_feed`): Calls `live_meta_labels.clear()` (`L2265`) before rebuilding visible post cards so old detached controls are garbage-collected cleanly, then renders matching cards or empty states (`1.5`).
- **`L2307–L2329`** (`on_pubsub_message`, `on_search`, `go_home`): Live PubSub listener and search/home handlers.
- **`L2331–L2450`** (`focus_search`): `"Search Components"` bottom sheet with live result counter and deduplicated `"Quick Tags"` chips (`on_click=lambda ev, tag=t: apply_query(tag, True)` at `L2405`, `2.2`).
- **`L2452–L2601`** (`open_notifications`): 2-tab (`For You` personal likes/comments vs `Global Uploads`) notification center. Inside `_render_cards` (`L2537–L2544`), each notification renders `format_time_ago(n.get("created_at"), n.get("meta", "Just now"))` so notification ages update dynamically every time the sheet opens!

---

### Section 14: Create Post Sheet with Unix Timestamp Stamping ([main.py](src/main.py#L2604-L2849))
**ECE 111 Topics:** `1.3–1.5`, `2.1–2.2`, `3.1`, `3.3: Polymorphism`

- **`L2604–L2689`**: Initializes `draft_media`, form inputs (`desc`, `price`, `labels`, `loc`, `img_url_field`), upload progress spinner, instant `bytes` / URL polymorphic `ft.Image` preview (`set_done` at `L2656–L2671`, `3.3`), and device photo picker button.
- **`L2691–L2770`** (`async def submit(e)`):
  - Validates inputs, resolves optional external image URLs off-thread, parses comma-separated tags via list comprehension (`L2721–L2723`), and formats `₱` price (`L2724–L2729`).
  - **`L2731–L2762`**: Captures `now_ts = time.time()` (`L2731`, `5.1`) and stamps `"created_at": now_ts` on **both** `new_post` (`L2737`) and the `"global"` upload notification (`L2760`), inserting both at index `0` and syncing to Supabase + connected peers!
- **`L2772–L2849`**: Creates `post_btn` via `loading_pill_btn`, `"Posting as ..."` row, legacy WebView APK update banner (`Compshare v1.5`, `L2796–L2829`), and opens `"Create Post"` via `show_sheet`.

---

### Section 15: Individual Gmail Sign-In & Create Account Sheet ([main.py](src/main.py#L2852-L3171))
**ECE 111 Topics:** `1.3–1.5`, `2.1–2.2`, `3.1–3.2`, `3.4: Encapsulation & PBKDF2 Security`, `4.1`

- **`L2852–L2932`**: Tabbed `"Sign In"` / `"Create Account"` state (`mode_state`), signup auto-crop avatar preview & closures (`su_av_progress`, `su_av_done`, `su_av_error`), and input fields.
- **`L2934–L2977`** (`async def do_signin(e)`): Validates `@gmail.com`, hashes password off-thread with stored salt (`asyncio.to_thread(_hash_password, ...)`), verifies with `hmac.compare_digest`, restores account session, and persists HMAC token.
- **`L2979–L3044`** (`async def do_signup(e)`): Validates name, Gmail, `len(raw_pw) >= 6`, and uniqueness (`raw_email in ACCOUNTS`), generates PBKDF2 hash + Gravatar fallback in `_create_account_bg()`, saves to `ACCOUNTS`, and signs in.
- **`L3046–L3171`**: Segmented tab switcher (`refresh_tabs`, `switch_mode`), optional `GoogleOAuthProvider` flow (`start_oauth`), and `show_sheet("Gmail Account", ...)`.

---

### Section 16: Profile Settings, Compshare Startup Splash, Live Timestamp Ticker & Server Entry ([main.py](src/main.py#L3174-L3551))
**ECE 111 Topics:** `1.1: __name__ == "__main__"`, `1.5: Async while True Loop`, `2.1–2.2: Coroutines & Closures`, `3.1: OOP (ft.Stack, animate_opacity)`, `4.1: Exception Handling`

#### 16A. `open_profile_settings` ([main.py](src/main.py#L3174-L3397))
- Filters user's posts (`mine`), wires live `1:1` auto-crop profile photo replacement (`on_av_progress`, `on_av_done`, `on_av_error`), computes live `Posts / Likes / Comments` stats (`L3258–L3286`), and handles `save_profile`, `sign_out`, and `switch_account`.

#### 16B. Root `ft.Stack`, Animated Compshare Startup Splash & Live 30s Timestamp Ticker ([main.py](src/main.py#L3399-L3510))
- **`L3399–L3424`**: Initializes header & feed and builds `main_shell = ft.SafeArea(...)` containing `build_header`, `feed`, and `build_nav` (`3.1`).
- **`L3426–L3477`** (**COMPSHARE by MOS technologies inc.** Startup Splash Overlay):
  - **`L3426–L3427`**: Checks `client_ua` (`show_flet_splash = "CompshareAPK/" not in client_ua`) so web browsers and desktop windows display the Flet startup splash, while the native **Compshare Android APK** (which already shows its native Android startup splash) transitions directly into the feed without double-splashing!
  - **`L3429–L3470`**: Instantiates `splash_overlay = ft.Container(..., bgcolor="#080B12", opacity=1.0, animate_opacity=350, visible=show_flet_splash)` (`3.1`) displaying `/compshare_logo.png` (`136×136` transistor icon), bold **`COMPSHARE`** (`28px`), **`by MOS technologies inc.`** (`14px`), and an `ACCENT` `ft.ProgressRing`.
  - **`L3472–L3477`**: Mounts `ft.Stack([main_shell, splash_overlay], expand=True)` (`3.1`) onto `page` so `splash_overlay` layers cleanly over `main_shell`.
- **`L3479–L3494`** (`async def _dismiss_splash()`): Coroutine closure (`2.1`, `2.2`) launched via `page.run_task(_dismiss_splash)` that holds the startup splash for `1.6s` (`await asyncio.sleep(1.6)`), fades `splash_overlay.opacity = 0.0` over `350ms`, waits `0.38s`, and sets `splash_overlay.visible = False`.
- **`L3496–L3509`** (`async def _tick_post_timestamps()`): **Live Feed Timestamp Ticker (`1.5`, `2.1`, `2.2`, `4.1`)**:
  - Runs `while True: await asyncio.sleep(30)` (`L3497–L3498`) in the background of each active client session.
  - Iterates over `for lbl_ctrl, post_ref in list(live_meta_labels):` (`1.4` shallow list copy + tuple unpacking), recomputes `updated_meta = format_post_meta(post_ref)`, and whenever a minute/hour/day boundary crosses (`lbl_ctrl.value != updated_meta`), updates only that `ft.Text` label (`lbl_ctrl.update()`) — exiting cleanly (`except Exception: return`, `4.1`) once the client disconnects!

#### 16C. Session Restore, `run_server()` & `__main__` Guard ([main.py](src/main.py#L3512-L3551))
- **`L3512–L3534`**: Restores HMAC-verified `cl_gmail_session` or `cl_guest_likes` from client `SharedPreferences` inside `try/except Exception: pass` (`4.1`).
- **`L3537–L3547`** (`run_server`): Reads `PORT` (`8550` default), starts `start_keep_alive()`, and runs `ft.run(main, view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=port, upload_dir=TEMP_UPLOAD_FOLDER, assets_dir=TEMP_UPLOAD_FOLDER)`.
- **`L3550–L3551`** (`if __name__ == "__main__": run_server()`): Module execution entry point (`1.1`, `5.1`).

---

## Part 3 — Line-by-Line Study Guide for [feed_ui.py](feed_ui.py) (`L1–L18`) & Packaging

- **`L1–L2`** (`import os`, `import sys`): Standard library OS and module-path imports (`5.1`).
- **`L4–L7`** (`ROOT_DIR`, `SRC_DIR`, `if SRC_DIR not in sys.path: sys.path.insert(0, SRC_DIR)`): Prepends `src/` to `sys.path` (`1.3`, `1.4`, `5.1`).
- **`L9–L11`** (`from main import *`, `import flet as ft`, `from main import TEMP_UPLOAD_FOLDER, main`): Demonstrates wildcard, aliased, and explicit symbol imports (`5.1`).
- **`L13–L18`** (`if __name__ == "__main__": ft.run(main, upload_dir=TEMP_UPLOAD_FOLDER, assets_dir=TEMP_UPLOAD_FOLDER)`): Launches **Compshare** as a native desktop app (`1.1`).
- **[requirements.txt](requirements.txt) & [pyproject.toml](pyproject.toml)**: Declares `Compshare` (`version = "1.5.0"`, `company = "MOS technologies inc."`) and external dependencies (`flet>=1.1.2`, `supabase`, `Pillow`) inside `.venv` (`5.2`).

---

## Part 4 — `ECE 111` Capstone Oral Defense Q&A Cheat-Sheet

1. **"Where are the 4 Pillars of Object-Oriented Programming (`Module III`) in Compshare?"**
   - **Encapsulation (`3.4`):** Private `_`-prefixed module locks/helpers (`_STORE_LOCK`, `_MEDIA_CACHE`, `_infer_media_timestamp`, `_hash_password`, `_upload_json_to_supabase`) + per-session state (`profile`, `liked_ids`, `live_meta_labels`, and `busy` inside `loading_pill_btn` at `L1035`) encapsulated inside lexical closures.
   - **Abstraction (`3.5`):** `format_time_ago()` & `format_post_meta()` (`L660–L692`) hide timezone conversion and elapsed-time math; `store_image_bytes()` (`L320–L342`) hides EXIF rotation, Pillow `256×256` cropping, SHA-256 naming, and Supabase backup; `avatar()`, `field()`, `loading_pill_btn()`, and `show_sheet()` abstract complex UI widget trees.
   - **Inheritance (`3.2`):** UI widgets inherit from Flet's `Control` (`Stack`, `Container`, `Row`, `Column`, `Image`, `TextField`), `FilePicker` & `SharedPreferences` inherit from `ft.Service` (`_attach_service` at `L164`), and `ImportError`, `OSError`, `TypeError`, `ValueError` inherit from `Exception`.
   - **Polymorphism (`3.3`):** `show_sheet(title_ctrl, ...)` (`L1769–L1775`) accepts either a `str` or any `ft.Control` subclass; `avatar()` / `ft.Image.src` (`L950–L953`, `L2660–L2666`) accept either a `str` path or raw `bytes`; `_wrapped_click` (`L1076–L1079`) runs both `async def` coroutines and synchronous functions.

2. **"How did you implement live 'time posted' timestamps so posts don't stay stuck on 'Just now'?"**
   - Every new post, comment, and notification stamps `"created_at": time.time()` (`L1821`, `L2033`, `L2731–L2760`, `Module V: 5.1`).
   - For older posts created before `created_at` existed, `_infer_media_timestamp()` (`L648–L657`) uses a regular expression `r"_(1\d{9})_"` to recover the exact 10-digit Unix upload time embedded in the image filename, and `load_initial_state()` (`L793–L830`) persists backfilled timestamps permanently to Supabase.
   - `format_time_ago()` (`L660–L682`) uses integer floor division `//` (`Module I: 1.3`) and `if` branches (`1.5`) to convert elapsed seconds into `"Just now"`, `"Xm ago"`, `"Xh ago"`, `"Xd ago"`, or a `UTC+8` Philippine `datetime` date (`"Dec 8"`), while `_tick_post_timestamps()` (`L3496–L3509`) runs an async `while True` loop every 30 seconds updating visible `ft.Text` timestamp controls live in place!

3. **"How does the 'COMPSHARE by MOS technologies inc.' startup screen work (`Module II & III`)?"**
   - At server startup (`L50–L70`), `os.walk` stages **Compshare** icons, `manifest.json`, and `loading-animation.png` into `TEMP_UPLOAD_FOLDER`.
   - Inside `main(page)` (`L3402–L3494`), an `ft.Stack` layers `splash_overlay` (`animate_opacity=350`) above `main_shell`, and `_dismiss_splash()` runs asynchronously via `page.run_task(...)` to fade `opacity` from `1.0` to `0.0` after `1.6s` while client session restoration runs concurrently in the background.

4. **"Why use a `set` for `liked_ids`, a `dict` for `ACCOUNTS`, and a `list` for `POSTS` (`Module I: 1.4`)?"**
   - `POSTS` is an ordered newest-first sequence (`list`), `ACCOUNTS` maps unique Gmail keys to account profiles in `O(1)` time (`dict`), and `liked_ids` prevents duplicate likes with `O(1)` `pid in liked_ids` membership checks (`set`).
