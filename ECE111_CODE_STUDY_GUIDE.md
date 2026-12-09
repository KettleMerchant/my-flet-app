# ECE 111 Complete Line-by-Line Code Study Guide — Component Locator

**Course:** `ECE 111 – Computer Programming (Object-Oriented Programming)` (`AY 2026–2027`, BS Electronics Engineering `EcE 1A`, 1st Year, 1st Semester)  
**LMS Reference:** USeP Virtual Environment (`https://uve.usep.edu.ph/course/view.php?id=11465`) · Instructor: **Engr. Von Patrick C. Denorte**  
**Application Source Files:** [main.py](src/main.py) (`3,334` lines) · [feed_ui.py](feed_ui.py) (`18` lines) · [requirements.txt](requirements.txt) · [pyproject.toml](pyproject.toml)

> [!IMPORTANT]
> Every single line of your **Component Locator** app (`L1–L3334` of [main.py](src/main.py) and `L1–L18` of [feed_ui.py](feed_ui.py)) is accounted for below in consecutive order with clickable line-range links, plain-English explanations, and exact mappings to your **USeP UVE ECE 111** syllabus topics (`1.1` through `5.2`) for your **Final Project Submission & Presentation (`SA2`, 40% of final grade)**.

---

## Part 1 — USeP UVE `ECE 111` Course & Capstone Map

### 1.1 Course Learning Outcomes (`CLO1–CLO3`) in Your Project

| USeP UVE Outcome | Official Syllabus Requirement | How Component Locator Demonstrates It |
| :--- | :--- | :--- |
| **`CLO1`** | Design, implement, and test OOP-based programs from lab tasks and specifications. | Built a multi-screen component marketplace using Flet UI Control objects (`ft.Page`, `ft.Container`, `ft.ListView`, `ft.BottomSheet`, `ft.FilePicker`, `ft.SharedPreferences`), Pillow `Image` objects, and `threading.Thread` / `Lock` objects. |
| **`CLO2`** | Independently explore, apply, and document solutions using OOP concepts and language constructs. | Implemented custom UI factory abstractions (`avatar`, `field`, `loading_pill_btn`, `show_sheet`), lexical closures for encapsulated state, PBKDF2 + HMAC account security, and same-origin media caching. |
| **`CLO3`** | Apply appropriate tools, techniques, and structured coding practices to develop functional OOP solutions. | Managed isolated dependencies via `.venv` & [requirements.txt](requirements.txt), deployed on Render with a daemon keep-alive thread, backed up JSON + media to Supabase Cloud Storage, and packaged an Android APK. |

### 1.2 Master Mapping Table: USeP UVE Modules I–V → Exact Code Lines

| USeP UVE Module & Subtopic | Core Programming Concepts | Key Line Ranges in [main.py](src/main.py) & [feed_ui.py](feed_ui.py) |
| :--- | :--- | :--- |
| **`1.1` Basics** | Syntax, constants/variables, `print()`, `__name__ == "__main__"` entry point | `L34–L70`, `L113–L127`, `L731–L734`, `L3333–L3334`, [feed_ui.py](feed_ui.py#L13-L18) |
| **`1.2` Data Types** | `str`, `int`, `float`, `bool`, `bytes`, `None`, type hints (`str \| None`, `tuple[bytes, str]`) | `L72`, `L83`, `L129–L143`, `L153`, `L227`, `L302–L306`, `L446`, `L462` |
| **`1.3` Operators** | Arithmetic (`//`, `*`, `+`, `-`), comparison, logical (`and`, `or`, `not`), `in`, `is`, ternary `a if c else b`, `*` / `**` unpacking | `L66–L70`, `L135–L139`, `L241`, `L860`, `L921`, `L1681`, `L1761–L1771`, `L2594–L2598`, `L2701` |
| **`1.4` Data Structures** | `str` slicing/f-strings, `list` & list comprehensions, `dict` (`.get()`, `.setdefault()`), `set` (`.add()`, `.discard()`), `tuple` unpacking | `L129–L143`, `L216–L224`, `L514–L522`, `L634–L663`, `L738–L760`, `L1203–L1215`, `L1251–L1256`, `L1330–L1339`, `L2255–L2266` |
| **`1.5` Control Structures** | `if / elif / else`, `for` loops, nested loops with `break` & `continue`, `while True` daemon loop | `L48–L52`, `L87–L94`, `L267–L282`, `L593–L603`, `L631–L663`, `L854–L879`, `L2144–L2181`, `L2257–L2266` |
| **`2.1` Basic Functions** | `def` & `async def`, default args, keyword args, `**kw`, tuple return values, `global` vs local scope | `L86`, `L153`, `L302`, `L667–L668`, `L829–L922`, `L1322`, `L3320` |
| **`2.2` Advanced Functions** | Nested functions, lexical closures, first-class callbacks, `lambda` expressions (including default-arg capture `tag=t`) | `L935–L1001`, `L1114`, `L1242–L1273`, `L1474–L1490`, `L1668`, `L2045`, `L2208–L2230`, `L2281`, `L2460–L2461` |
| **`2.3` Decorators** | Function wrapping (`_wrapped_click` wrapping `on_click` to add double-click lock, async detection & error recovery) | `L925–L1001` (specifically `_wrapped_click` at `L970–L980`) |
| **`3.1` OOP Fundamentals** | Classes, object instantiation, attributes/properties, method calls (`.update()`, `.upload()`, `.open()`, `.save()`) | `L90`, `L101–L106`, `L127`, `L141–L142`, `L157–L177`, `L881–L892`, `L1323–L1345`, `L1538–L1545`, `L3268–L3292` |
| **`3.2` Inheritance** | Flet widget class hierarchy (`Control` → `Container`, `Row`, `Column`, `Image`; `Service` → `FilePicker`, `SharedPreferences`; `Exception` → `ImportError`, `OSError`) | `L20`, `L51`, `L146–L150`, `L936`, `L1342–L1343`, `L1538–L1547`, `L1660`, `L1674–L1685` |
| **`3.3` Polymorphism** | Runtime type polymorphism & duck typing (`show_sheet` accepting `ft.Control` or `str`; `ft.Image.src` accepting `bytes` or `str`; sync vs `async` callbacks) | `L848–L851`, `L974–L977`, `L1658–L1664`, `L2529–L2535`, `L2769–L2773` |
| **`3.4` Encapsulation** | Private `_`-prefixed module helpers & locks + closure-hidden mutable dictionaries (`busy`, `profile`, `liked_ids`, `draft_media`, `mode_state`, `tab_state`) | `L86`, `L141–L146`, `L209–L299`, `L446–L664`, `L933`, `L1330–L1339`, `L2371`, `L2474`, `L2719–L2720` |
| **`3.5` Abstraction** | High-level interfaces hiding complex pipelines (`store_image_bytes`, `resolve_media_src`, `avatar`, `field`, `loading_pill_btn`, `show_sheet`) | `L153–L206`, `L302–L324`, `L397–L434`, `L838–L1001`, `L1655–L1686` |
| **`4.1` Exception Handling** | `try / except / finally`, specific exceptions (`ImportError`, `OSError`) vs general `Exception`, cleanup guarantees | `L18–L32`, `L49–L52`, `L74–L77`, `L89–L94`, `L538–L624`, `L973–L980`, `L3295–L3317` |
| **`4.2` File Handling** | Context managers `with open(..., "rb" / "wb" / "r", encoding="utf-8") as f:` for safe binary & UTF-8 text I/O | `L274`, `L320–L321`, `L343–L344`, `L384–L385`, `L427–L428`, `L539–L540`, `L675–L676`, `L700–L701`, `L1460–L1461` |
| **`4.3` Advanced File Ops** | `json.load` / `json.dumps`, atomic `.tmp` write + `os.replace`, `io.BytesIO` in-memory binary streams, `shutil.copyfile`, `os.makedirs` | `L40`, `L50`, `L157`, `L175–L177`, `L497`, `L537–L541`, `L620–L624`, `L761` |
| **`5.1` Modules & Packages** | Standard library imports, `import ... as ...` aliasing, `from ... import ...`, `sys.path` package resolution | `L1–L33`, [feed_ui.py](feed_ui.py#L1-L11) |
| **`5.2` Virtual Env & Packages** | `.venv`, `pip` / `uv`, external libraries (`flet`, `supabase`, `Pillow`) | [requirements.txt](requirements.txt), [pyproject.toml](pyproject.toml) |

### 1.3 System Architecture Flowchart

```mermaid
flowchart LR
    Launcher["feed_ui.py / run_server() (Mod 5.1, 1.1)"] --> Main["async def main(page) (Mod 2.1, 3.1)"]
    KeepAlive["start_keep_alive() Daemon Thread (Mod 1.5, 3.1)"] --> Render["Render Web Host"]
    Main --> Factories["UI Factories: avatar, field, loading_pill_btn, show_sheet (Mod 2.2, 2.3, 3.3, 3.5)"]
    Main --> Media["Pillow + Same-Origin Media Engine (Mod 3.5, 4.2, 4.3)"]
    Main --> Auth["PBKDF2 + HMAC Gmail Accounts & SharedPreferences (Mod 3.4, 5.1)"]
    Media --> Storage["Local JSON / uploads + Supabase Cloud Storage (Mod 4.1, 4.2, 4.3)"]
    Auth --> Storage
```

---

## Part 2 — Complete Line-by-Line Walkthrough of [main.py](src/main.py) (`L1–L3334`)

---

### Section 1: Standard Library & Optional Third-Party Imports ([main.py](src/main.py#L1-L33))
**ECE 111 Topics:** `5.1: Modules and Packages`, `5.2: Virtual Environments and Package Managers`, `4.1: Exception Handling`, `1.2: Data Types (None)`

- **`L1`** (`import asyncio`): Imports Python's asynchronous event-loop module so UI handlers (`async def`) and background thread offloading (`asyncio.to_thread`) never freeze the mobile/web screen (`5.1`).
- **`L2`** (`import hashlib`): Imports cryptographic hashing algorithms (`SHA-256` for media/URL fingerprints & `PBKDF2-HMAC-SHA256` for passwords, plus `MD5` for Gravatar URLs) (`5.1`).
- **`L3`** (`import hmac`): Imports Keyed-Hashing for Message Authentication so login session tokens cannot be forged (`5.1`).
- **`L4`** (`import io`): Imports in-memory stream classes (`io.BytesIO`) to treat raw `bytes` in RAM like an open image file (`4.3`, `5.1`).
- **`L5`** (`import json`): Imports JSON serialization/deserialization to convert Python dictionaries/lists into `.json` files and cloud payloads (`4.3`, `5.1`).
- **`L6`** (`import mimetypes`): Guesses standard HTTP MIME types (such as `"image/jpeg"` or `"image/png"`) from filenames (`5.1`).
- **`L7`** (`import os`): Provides operating-system path manipulation (`os.path.join`), directory creation (`os.makedirs`), atomic file replacement (`os.replace`), and environment variable lookups (`os.environ`) (`4.3`, `5.1`).
- **`L8`** (`import re`): Imports regular expressions for sanitizing filenames and validating `@gmail.com` email addresses (`5.1`).
- **`L9`** (`import secrets`): Generates cryptographically strong random hex salts (`secrets.token_hex(16)`) for password security (`5.1`).
- **`L10`** (`import shutil`): Provides high-level file copying (`shutil.copyfile`) to stage the bundled Android `.apk` into the web assets folder (`4.3`, `5.1`).
- **`L11`** (`import threading`): Enables background `Thread` execution (Render keep-alive & non-blocking cloud saves) and `Lock` mutual exclusion (`3.1`, `5.1`).
- **`L12`** (`import time`): Provides Unix timestamps (`time.time()`) and sleep delays (`time.sleep()`) (`5.1`).
- **`L13`** (`import urllib.parse`): Parses and URL-encodes query strings (e.g., Google Maps search queries and URL paths) (`5.1`).
- **`L14`** (`import urllib.request`): Performs HTTP `GET` requests for keep-alive pings, external image caching, and Supabase public URL fallback (`5.1`).
- **`L15`** (`import uuid`): Generates universally unique hexadecimal IDs (`uuid.uuid4().hex`) for posts, user IDs, and temporary sync filenames (`5.1`).
- **`L16`** (`import flet as ft`): Imports the external **Flet** GUI framework (`5.2`) under the module alias `ft` (`5.1`) so classes are accessed cleanly as `ft.Page`, `ft.Container`, etc.
- **`L17`**: Blank separator line organizing standard imports from optional dependency blocks (`1.1`).
- **`L18–L23`** (`try: from PIL import Image as PilImage, ImageOps as PilImageOps` / `except ImportError:`): Attempts to import **Pillow** classes (`PilImage`, `PilImageOps`) using aliases (`5.1`, `5.2`). If Pillow is not installed in the current environment, `except ImportError` (`4.1`, `3.2` subclass of `Exception`) catches the error gracefully and sets both variables to `None` (`1.2`) so the app still runs without crashing.
- **`L24`**: Blank separator line.
- **`L25–L28`** (`try: from flet.auth.providers import GoogleOAuthProvider` / `except ImportError: GoogleOAuthProvider = None`): Safely imports Flet's `GoogleOAuthProvider` class (`3.2`, `5.1`) and falls back to `None` if unavailable (`4.1`).
- **`L29–L33`** (`try: from supabase import create_client` / `except ImportError: create_client = None`): Safely imports the `create_client` factory function from the external `supabase` package (`5.2`), defaulting to `None` in local-only environments (`4.1`).

---

### Section 2: Environment Config, File Paths, Bundled APK Staging & Supabase Client ([main.py](src/main.py#L34-L78))
**ECE 111 Topics:** `1.1: Basics`, `1.2: Data Types`, `1.3: Operators`, `1.4: Data Structures (dict/str)`, `1.5: Control Structures`, `3.1: OOP`, `4.1: Exception Handling`, `4.3: Advanced File Operations`

- **`L34`** (`SECRET_KEY = os.environ.setdefault(...)`): Reads `FLET_SECRET_KEY` from `os.environ` (which behaves like a `dict`, `1.4`), inserting `"test-tunnel-secret-key-2026"` if unset. Flet uses this key to sign upload URLs, and our app reuses it for HMAC session tokens.
- **`L35–L36`**: Blank lines separating secret setup from filesystem constants.
- **`L37`** (`BASE_DIR = os.path.dirname(os.path.abspath(__file__))`): Uses the built-in module variable `__file__` (`1.1`, `5.1`) to compute the absolute folder path containing `main.py` (`src/`).
- **`L38`** (`TEMP_UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")`): Builds a cross-platform path to `src/uploads`, which doubles as Flet's `upload_dir` and same-origin `assets_dir` (`4.3`).
- **`L39`** (`ASSETS_SRC_FOLDER = os.path.join(BASE_DIR, "assets")`): Points to `src/assets` where static bundled files live.
- **`L40`** (`os.makedirs(TEMP_UPLOAD_FOLDER, exist_ok=True)`): Creates `src/uploads` if missing; keyword argument `exist_ok=True` (`2.1`) suppresses `FileExistsError` if it already exists (`4.3`).
- **`L41–L43`** (`LOCAL_POSTS_FILE`, `LOCAL_ACCOUNTS_FILE`, `LOCAL_NOTIFS_FILE`): String constants (`1.1`, `1.2`) defining local JSON backup paths (`posts_data.json`, `accounts_data.json`, `notifs_data.json`).
- **`L44–L45`**: Blank separator lines.
- **`L46–L47`** (`BUNDLED_APK_SRC`, `BUNDLED_APK_DST`): Source path (`src/assets/component-locator.apk`) and public destination path (`src/uploads/component-locator.apk`).
- **`L48–L52`** (`if os.path.exists(BUNDLED_APK_SRC): try: shutil.copyfile(...) except OSError: pass`): Conditional check (`1.5`) + `try/except OSError` (`4.1`) that copies the bundled APK (`4.3`) into the served folder at startup while ignoring read-only filesystem errors.
- **`L53`**: Blank separator line.
- **`L54–L55`** (`SUPABASE_URL`, `SUPABASE_KEY`): Reads Supabase credentials from environment variables using `.get(key, "")` (`1.4`) and `.rstrip("/")` (`1.4` string method) to normalize trailing slashes.
- **`L56–L62`** (`BUCKET_NAME` through `REMOTE_NOTIFS_SNAPSHOT_DIR`): String constants naming the Supabase Storage bucket (`"uploads"`), primary JSON state objects (`_feed_posts.json`, `_user_accounts.json`, `_feed_notifs.json`), and timestamped snapshot backup folders.
- **`L63`**: Blank separator line.
- **`L64–L65`** (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`): Reads optional Google OAuth credentials and strips surrounding whitespace with `.strip()` (`1.4`).
- **`L66–L70`** (`PUBLIC_APP_URL = (os.environ.get("PUBLIC_APP_URL") or os.environ.get("RENDER_EXTERNAL_URL") or "https://my-flet-app-djur.onrender.com").rstrip("/")`): Chains Python's short-circuit `or` logical operator (`1.3`) to pick the first non-empty URL string, then strips any trailing `/`.
- **`L71`**: Blank separator line.
- **`L72`** (`supabase = None`): Initializes the global Supabase client reference to `None` (`1.2`).
- **`L73–L77`** (`if create_client and SUPABASE_URL and SUPABASE_KEY:` ... `supabase = create_client(...)`): Uses logical `and` (`1.3`) to verify all three prerequisites are truthy, instantiates the Supabase client object (`3.1`) inside a `try/except Exception as ex` guard (`4.1`), and logs any initialization error using an f-string (`1.4`) with `flush=True` (`1.1`).
- **`L78–L79`**: Blank separator lines.

---

### Section 3: Render Keep-Alive Background Daemon Thread ([main.py](src/main.py#L80-L111))
**ECE 111 Topics:** `1.2: Data Types`, `1.5: Control Structures (while True)`, `2.1: Basic Functions`, `3.1: OOP (Thread & Request objects)`, `3.4: Encapsulation`, `4.1: Exception Handling`, `4.2: File/Resource Context Managers`

- **`L80–L82`** (`KEEP_ALIVE_URL = ...`): Selects `KEEP_ALIVE_URL` or Render's automatic `RENDER_EXTERNAL_URL` using `or` (`1.3`).
- **`L83`** (`KEEP_ALIVE_INTERVAL = int(os.environ.get("KEEP_ALIVE_INTERVAL", 600))`): Explicit type casting with `int(...)` (`1.2`) so the ping interval defaults to `600` seconds (10 minutes), preventing Render's free tier from sleeping after inactivity.
- **`L84–L85`**: Blank separator lines.
- **`L86`** (`def _keep_alive_loop(url: str, interval: int):`): Defines a private helper function (`3.4` leading underscore convention) with type-annotated parameters (`1.2`, `2.1`).
- **`L87`** (`while True:`): Infinite `while` loop (`1.5`) that runs continuously for the lifetime of the server process.
- **`L88`** (`time.sleep(interval)`): Pauses only this background thread for `interval` seconds before the next self-ping.
- **`L89–L94`** (`try:` ... `except Exception as ex:`):
  - **`L90`**: Instantiates a `urllib.request.Request` object (`3.1`) with a custom `"User-Agent"` header dictionary (`1.4`).
  - **`L91`**: Opens the HTTP connection using a `with ... as resp:` context manager (`4.2`) so the network socket closes automatically even if an error occurs.
  - **`L92`**: Prints the HTTP status attribute `resp.status` (`3.1`, `1.1`).
  - **`L93–L94`**: Catches any network timeout/error (`4.1`) so a temporary hiccup never kills the keep-alive thread.
- **`L95–L96`**: Blank separator lines.
- **`L97–L100`** (`def start_keep_alive():` + `if not KEEP_ALIVE_URL:`): Public starter function (`2.1`). Uses `if not ...: return` early-return guard (`1.3`, `1.5`) when running locally without a public Render URL.
- **`L101–L106`** (`threading.Thread(target=_keep_alive_loop, args=(...), daemon=True, name="keep-alive").start()`): Instantiates a `threading.Thread` object (`3.1`), passes `_keep_alive_loop` as a first-class function reference (`2.2`), passes arguments as a `tuple` (`1.4`), sets `daemon=True` so the thread exits automatically when the main program stops, and invokes `.start()` (`3.1`).
- **`L107–L111`**: Logs confirmation that keep-alive pinging is active (`1.1`) followed by blank lines.

---

### Section 4: UI Theme Constants, Global State Structures, Thread Locks & `_attach_service` ([main.py](src/main.py#L113-L151))
**ECE 111 Topics:** `1.1: Basics`, `1.2: Data Types`, `1.3: Operators (ternary)`, `1.4: Data Structures`, `3.1: OOP`, `3.2: Inheritance`, `3.4: Encapsulation`

- **`L113–L126`** (`ACCENT = "#FF4D5E"` through `GMAIL_BLUE = "#4285F4"`): Module-level uppercase string constants (`1.1`, `1.2`) centralizing the dark-mode color palette so theme changes happen in one place.
- **`L127`** (`CENTER = ft.Alignment(0, 0)`): Instantiates an `ft.Alignment` object (`3.1`) at coordinates `(0, 0)` (dead center) for reuse across containers.
- **`L128`**: Blank separator line.
- **`L129`** (`POSTS: list[dict] = []`): Type-annotated global `list` of post `dict` records (`1.2`, `1.4`).
- **`L130`** (`ACCOUNTS: dict[str, dict] = {}`): Global `dict` mapping lowercase Gmail strings to account profile dictionaries (`1.4`) for `O(1)` lookup speed.
- **`L131`** (`NOTIFICATIONS: list[dict] = []`): Global `list` storing recent personal and global notification dictionaries (`1.4`).
- **`L132–L140`** (`CLOUD_SYNC_STATE = {...}`): Dictionary tracking cloud status using `bool(supabase)` conversion (`1.2`) and a conditional ternary expression `"Connected..." if supabase else "Local mode..."` (`1.3`).
- **`L141–L142`** (`_STORE_LOCK = threading.Lock()`, `_MEDIA_LOCK = threading.Lock()`): Private mutex `Lock` objects (`3.1`, `3.4`) preventing race conditions when multiple threads read/write JSON or media files simultaneously.
- **`L143`** (`_MEDIA_CACHE: dict[str, str] = {}`): Private in-memory lookup table (`1.4`, `3.4`) mapping storage keys / external URLs to resolved same-origin paths (`"/filename.jpg"`).
- **`L144–L145`**: Blank separator lines.
- **`L146–L151`** (`def _attach_service(page: ft.Page, svc) -> None:`):
  - **`L146`**: Private helper (`3.4`) accepting an `ft.Page` object and any `ft.Service` subclass (`FilePicker`, `SharedPreferences` — `3.2: Inheritance` & `3.3: Polymorphism`).
  - **`L147–L148`**: Uses OOP reflection functions `getattr(svc, "_auto_register", False)` and `hasattr(page, "_services")` (`3.1`) to avoid double-registering services on Flet 1.1.4+.
  - **`L149–L150`**: Uses `not in` membership operator (`1.3`) before calling `page.services.append(svc)` (`1.4` list mutation).

---

### Section 5: Pillow Image Processing Abstractions ([main.py](src/main.py#L153-L207))
**ECE 111 Topics:** `1.2: Data Types (bytes, tuple)`, `1.3: Operators`, `1.4: Data Structures`, `1.5: Control Structures`, `2.1: Basic Functions`, `3.1: OOP`, `3.5: Abstraction`, `4.1: Exception Handling`, `4.2: Context Managers`, `4.3: Advanced File Operations (BytesIO)`

#### 5A. `auto_crop_avatar_bytes` ([main.py](src/main.py#L153-L181))
- **`L153`** (`def auto_crop_avatar_bytes(raw_bytes: bytes, size: int = 256) -> tuple[bytes, str]:`): Function with default parameter `size=256` returning a 2-element `tuple` of `(cropped_bytes, filename)` (`1.2`, `1.4`, `2.1`, `3.5`).
- **`L154–L155`**: Guard clause (`1.3`, `1.5`) returning raw bytes unchanged if Pillow is unavailable or `raw_bytes` is empty.
- **`L156–L157`** (`try:` + `with PilImage.open(io.BytesIO(raw_bytes)) as im:`): Wraps raw `bytes` in an `io.BytesIO` memory stream (`4.3`, `3.1`) and opens it as a Pillow `Image` object inside a `with` context manager (`4.2`) so image memory is freed automatically.
- **`L158`** (`im = PilImageOps.exif_transpose(im)`): Reads smartphone camera EXIF orientation metadata and rotates upright so portrait selfies never appear sideways (`3.5`).
- **`L159–L167`** (`if im.mode in ("RGBA", "LA") or ...:`): Checks tuple membership (`1.3`, `1.4`) for transparent PNG/WebP images. If transparent, creates a dark theme background `PilImage.new("RGBA", rgba.size, (26, 30, 39, 255))` (`3.1`), composites the avatar onto it (`bg.alpha_composite(rgba)`), and converts to `"RGB"`; otherwise directly calls `im.convert("RGB")`.
- **`L169–L174`** (`cropped = PilImageOps.fit(...)`): Center-crops the image to an exact `256×256` 1:1 square using high-quality `LANCZOS` resampling and `centering=(0.5, 0.42)` (slightly above vertical center so faces stay framed cleanly).
- **`L175–L177`**: Instantiates an output `io.BytesIO()` buffer (`3.1`, `4.3`), calls `cropped.save(out, format="JPEG", quality=90, optimize=True)`, and returns `(out.getvalue(), "avatar_cropped.jpg")` (`1.4`).
- **`L178–L180`**: `except Exception as ex:` logs a warning and gracefully returns the original `raw_bytes` so a malformed image never crashes the upload (`4.1`).

#### 5B. `normalize_post_image_bytes` ([main.py](src/main.py#L183-L207))
- **`L183–L185`**: Defines post-photo optimizer accepting `raw_bytes` and `original_name = "photo.jpg"` (`2.1`).
- **`L186–L189`**: Early-return guards (`1.5`) skipping Pillow if unavailable or if `original_name.lower().endswith((".svg", ".gif"))` (preserving vector graphics and animated GIFs).
- **`L190–L194`**: Opens `BytesIO(raw_bytes)` (`4.2`, `4.3`), fixes EXIF rotation (`L192`), and if `max(im.size) > 1280` (`1.3`), calls `im.thumbnail((1280, 1280), PilImage.Resampling.LANCZOS)` (`3.1`) to shrink multi-megabyte 4000px phone photos down to fast-loading 1280px images while preserving aspect ratio.
- **`L195–L199`**: If the image has transparency (`im.mode in ("RGBA", "LA", "P")`), saves as optimized `PNG` into `BytesIO`, extracts the base filename via `os.path.splitext(original_name)[0] or "photo"`, and returns `(out.getvalue(), f"{base}.png")`.
- **`L200–L204`**: Otherwise converts to `"RGB"`, compresses as `JPEG` (`quality=86, optimize=True`), and returns `(out.getvalue(), f"{base}.jpg")`.
- **`L205–L207`**: `except Exception:` fallback returning `(raw_bytes, original_name)` (`4.1`).

---

### Section 6: Same-Origin Media Cache & Cloud Backup Engine ([main.py](src/main.py#L209-L444))
**ECE 111 Topics:** `1.3: Operators`, `1.4: Data Structures (set, dict, tuple)`, `1.5: Control Structures`, `2.1: Basic Functions`, `3.1: OOP`, `3.4: Encapsulation`, `3.5: Abstraction`, `4.1–4.3: Exception & File Handling`, `5.1: Standard Library`

> [!NOTE]
> Flet Web serves pages with `Cross-Origin-Embedder-Policy: require-corp`, which blocks raw cross-origin image URLs in mobile/desktop browsers. Section 6 abstracts away that entire browser restriction (`3.5: Abstraction`) by caching every uploaded or external photo into `TEMP_UPLOAD_FOLDER` (`/<filename>`) and backing it up to Supabase Storage.

#### 6A. `_guess_ext` ([main.py](src/main.py#L209-L225))
- **`L209–L214`**: Parses the URL path with `urllib.parse.urlparse(...).path`, unpacks `_, ext = os.path.splitext(clean_path)` (`1.4` tuple unpacking using `_` discard convention), lowercases `ext`, and checks membership in a `set` literal `{".jpg", ".jpeg", ".png", ...}` (`1.3`, `1.4`).
- **`L215–L224`**: Otherwise strips MIME parameters (`content_type.split(";")[0].strip().lower()`) and looks up the extension in a `mapping` dictionary via `mapping.get(ct, ".jpg")` (`1.4`).

#### 6B. `_download_storage_bytes` ([main.py](src/main.py#L227-L259))
- **`L227–L230`**: Private helper (`3.4`) returning `bytes | None` (`1.2`). Returns `None` immediately if Supabase isn't configured or `storage_key` is empty.
- **`L231–L236`**: Strategy 1 — attempts authenticated SDK download `supabase.storage.from_(BUCKET_NAME).download(storage_key)` (`3.1`) inside `try/except` (`4.1`).
- **`L238–L258`**: Strategy 2 — if SDK download is blocked by Storage RLS policies, retrieves the public URL (`get_public_url`), appends a millisecond cache-buster query string (`?t=...` or `&t=...` via ternary `sep`, `1.3`), sends an HTTP request (`urllib.request.Request` + `with urlopen(...) as resp:`, `3.1`, `4.2`), and returns `resp.read()` if `resp.status == 200`. Falls back to `None` (`L258`).

#### 6C. `_upload_media_to_supabase_sync` & `_upload_media_to_supabase_async` ([main.py](src/main.py#L261-L300))
- **`L261–L266`**: Synchronous uploader verifying `supabase` and `os.path.exists(local_path)`.
- **`L267–L282`**: Loops (`1.5`) over a 4-element `tuple` of option `dict`s (`1.4`), opening `local_path` in binary read mode `with open(local_path, "rb") as f:` (`4.2`) and calling `.upload(...)` (`3.1`). Retrying with `"image/jpeg"` and with/without `"upsert"` ensures buckets with strict MIME filters or missing `UPDATE` RLS policies still accept the backup. Returns `True` immediately on success.
- **`L283–L287`**: Logs the last error if all 4 attempts fail and returns `False`.
- **`L290–L299`** (`_upload_media_to_supabase_async`): Spawns a daemon `threading.Thread` (`3.1`) targeting `_upload_media_to_supabase_sync` so external image caching doesn't wait on cloud upload latency.

#### 6D. `store_image_bytes` ([main.py](src/main.py#L302-L325))
- **`L302–L312`**: High-level abstraction (`3.5`): routes `raw_bytes` to `auto_crop_avatar_bytes` when `is_avatar` is `True`, or `normalize_post_image_bytes` otherwise (`1.5`).
- **`L314–L318`**: Determines MIME type (`mimetypes.guess_type`), file extension (`_guess_ext`), a 12-character SHA-256 content hash (`hashlib.sha256(processed_bytes).hexdigest()[:12]` — `1.4` string slicing), and builds a unique filename `pfp_<timestamp>_<hash>.jpg` or `media_<timestamp>_<hash>.jpg`.
- **`L319–L324`**: Writes `processed_bytes` to `TEMP_UPLOAD_FOLDER` using `with open(local_path, "wb") as f:` (`4.2`), caches `"/" + storage_key` in `_MEDIA_CACHE` (`1.4`), backs up synchronously to Supabase (`L323`), and returns `(f"/{storage_key}", processed_bytes)`.

#### 6E. `cache_external_image` ([main.py](src/main.py#L327-L395))
- **`L327–L330`**: Cleans `url` and returns `None` if blank.
- **`L332–L348`**: Detects if `url` points to our own Supabase public bucket (`if supa_marker in url:`), extracts and sanitizes the filename with `re.sub(r"[^A-Za-z0-9._-]", "_", ...)` (`5.1`), returns `"/" + safe_key` if already on disk, or downloads and saves it via `with open(local_target, "wb") as f:` (`4.2`).
- **`L349–L356`**: Computes a deterministic 16-char SHA-256 hash of the URL (`url_hash`) and acquires `with _MEDIA_LOCK:` (`3.1`, `3.4`, `4.2` lock context manager) to scan `os.listdir(TEMP_UPLOAD_FOLDER)` (`1.5`) so identical external URLs are never downloaded twice.
- **`L358–L394`**: Downloads the remote image via `urllib.request.urlopen` (`timeout=10`), rejects HTML error pages (`if "text/html" in ctype.lower(): return None`), caps read size at `10 * 1024 * 1024` bytes (10 MB), auto-crops if `is_avatar=True` (`L376–L379`), writes to disk (`L384–L385`), updates `_MEDIA_CACHE`, triggers `_upload_media_to_supabase_async`, and returns `f"/{filename}"`. Catches all exceptions (`L392–L394`) and returns `None`.

#### 6F. `resolve_media_src` & `fetch_gravatar_avatar` ([main.py](src/main.py#L397-L444))
- **`L397–L402`** (`resolve_media_src`): Type-checks `isinstance(src, str)` (`3.3`) and strips whitespace.
- **`L404–L411`**: If `s` starts with `"http://"` or `"https://"`, checks `_MEDIA_CACHE` first (`O(1)` dict lookup, `1.4`), otherwise delegates to `cache_external_image`.
- **`L413–L421`**: For local keys (`"/media_....jpg"`), extracts `os.path.basename(s.lstrip("/"))`, checks `_MEDIA_CACHE`, and verifies `os.path.exists(local_path)` and `os.path.getsize(local_path) > 0`.
- **`L423–L434`**: **Self-healing cloud restore** — if Render restarted and wiped local disk, automatically re-downloads `key` from Supabase via `_download_storage_bytes(key)`, writes it back to `TEMP_UPLOAD_FOLDER` (`L427–L428`), caches it, and returns `f"/{key}"`.
- **`L437–L443`** (`fetch_gravatar_avatar`): Lowercases the user's Gmail, computes its MD5 hex digest (`hashlib.md5`), builds a Gravatar URL (`?s=256&d=404` so missing avatars return HTTP 404 instead of a generic placeholder), and caches/crops it via `cache_external_image(..., is_avatar=True)`.

---

### Section 7: Account Cryptography, Session Tokens & Gmail Validation ([main.py](src/main.py#L446-L477))
**ECE 111 Topics:** `1.2: Data Types`, `1.3: Operators`, `1.4: Data Structures (tuple/str)`, `2.1: Basic Functions`, `3.4: Encapsulation`, `5.1: Standard Library (secrets, hashlib, hmac, re)`

- **`L446–L451`** (`_hash_password(password: str, salt: str | None = None) -> tuple[str, str]`):
  - **`L447`**: Generates a fresh 16-byte (32-hex-char) cryptographic salt via `secrets.token_hex(16)` when creating an account, or reuses the saved `salt` when verifying login (`1.3` `or`).
  - **`L448–L450`**: Runs `hashlib.pbkdf2_hmac("sha256", ..., 120_000)` (`120,000` SHA-256 rounds, using Python numeric underscore literal `120_000` for readability, `1.2`) so plaintext passwords are **never** stored anywhere.
  - **`L451`**: Returns `(salt_hex, dk.hex())` (`1.4`).
- **`L454–L459`** (`_make_session_token(email: str) -> str`): Normalizes `email`, signs it with `hmac.new(SECRET_KEY.encode("utf-8"), clean.encode("utf-8"), hashlib.sha256).hexdigest()`, and returns `"email|signature"` for client `SharedPreferences`.
- **`L462–L471`** (`_verify_session_token(token: str | None) -> str | None`): Validates token structure (`"|" not in token`), splits from the right once via `token.rsplit("|", 1)` (`1.4`), recomputes the expected HMAC, and uses constant-time `hmac.compare_digest(sig, expected)` (preventing timing attacks) before trusting the saved email.
- **`L474–L476`** (`_is_valid_gmail(email: str) -> bool`): Uses `re.match(r"^[a-z0-9._%+-]+@(gmail\.com|googlemail\.com)$", e)` (`5.1`) wrapped in `bool(...)` (`1.2`) to enforce valid Gmail addresses.

---

### Section 8: Cloud & Local JSON Persistence Engine ([main.py](src/main.py#L479-L826))
**ECE 111 Topics:** `1.4: Data Structures (dict, list comprehensions)`, `1.5: Control Structures`, `2.1: Basic Functions (global scope)`, `3.1: OOP`, `3.4: Encapsulation`, `3.5: Abstraction`, `4.1: Exception Handling (try/except/finally)`, `4.2: File Handling`, `4.3: Advanced File Operations (JSON + atomic os.replace)`

#### 8A. `_pick_newer_state` & `_download_json_from_supabase` ([main.py](src/main.py#L479-L531))
- **`L479–L486`** (`_pick_newer_state`): Compares two state dictionaries by their `"updated_at"` Unix timestamps (`candidate.get("updated_at", 0) >= current.get("updated_at", 0)`), guaranteeing we never overwrite newer cloud data with older snapshots.
- **`L489–L500`**: Tries downloading and `json.loads(...)` parsing (`4.3`) the primary `.json` object from Supabase.
- **`L502–L510`**: Fallback 1 — checks the `.jpg`-named alias (`_feed_posts.jpg`) in case the Supabase bucket restricts uploads to `image/*` MIME types.
- **`L512–L530`**: Fallback 2 — lists the snapshot directory (`supabase.storage.from_(BUCKET_NAME).list(snap_dir)`), filters valid filenames with a **list comprehension** (`1.4`), sorts descending (`sorted(..., reverse=True)` so the newest millisecond timestamp is `names[0]`), downloads it, and returns the freshest state via `_pick_newer_state`.

#### 8B. `_upload_json_to_supabase` ([main.py](src/main.py#L533-L625))
- **`L533–L536`**: Acquires `with _STORE_LOCK:` (`3.4`, `4.2`) so concurrent saves serialize cleanly.
- **`L537–L543`**: **Atomic local file save (`4.3`)** — writes `payload_bytes` to `local_file + ".tmp"` first (`with open(tmp_local, "wb") as f:`), then atomically swaps it into place with `os.replace(tmp_local, local_file)` so a power loss mid-write can never corrupt `posts_data.json`.
- **`L545–L556`**: Returns early if `not supabase`; otherwise writes a temporary staging file `_sync_<uuid>.json` in `TEMP_UPLOAD_FOLDER`.
- **`L557–L604`**: Defines a 5-tier `attempts` list of `(method_name, obj_path, opts)` tuples (`1.4`) — trying JSON `upload` with upsert, JSON `update`, `.jpg`-aliased `upload` with upsert, `.jpg`-aliased `update`, and finally an immutable timestamped snapshot `upload` (which only needs `INSERT` permission, succeeding even if `UPDATE` RLS policy isn't added yet!). Breaks out of the `for` loop (`break`, `1.5`) as soon as `synced = True`.
- **`L605–L618`**: Updates `CLOUD_SYNC_STATE["ok"]` and `CLOUD_SYNC_STATE["detail"]` (`1.4`).
- **`L619–L624`** (`finally:`): **Guaranteed cleanup (`4.1`)** — executes whether the `try` block succeeded or raised an exception, removing `tmp_remote` via `os.remove(tmp_remote)` so temporary sync files never pile up on disk.

#### 8C. `_normalize_posts` & `load_initial_state` ([main.py](src/main.py#L627-L735))
- **`L627–L664`** (`_normalize_posts`): Validates loaded post lists (`1.5`), skipping non-dict entries with `continue` (`L633`), filling missing keys safely via `item.setdefault(...)` (`1.4`), resolving post images, author avatars, and comment avatars through `resolve_media_src(...)` (`L641–L661`), synchronizing `item["comments"] = len(item["comment_list"])`, and returning the sanitized `cleaned` list.
- **`L667–L668`** (`def load_initial_state(): global POSTS, ACCOUNTS, NOTIFICATIONS`): Uses Python's `global` keyword (`2.1: Variable Scope`) so assignments inside the function rebind the module-level `POSTS` and `NOTIFICATIONS` lists.
- **`L670–L693`**: Restores `ACCOUNTS` from Supabase first (`_download_json_from_supabase`), falling back to local UTF-8 `LOCAL_ACCOUNTS_FILE` (`with open(..., "r", encoding="utf-8") as f: json.load(f)`, `4.2`, `4.3`), clearing and repopulating `ACCOUNTS` with normalized `user_id`, `liked_ids`, and resolved `avatar_src`.
- **`L695–L710`**: Restores `POSTS` from Supabase or `LOCAL_POSTS_FILE` and runs `_normalize_posts(...)`.
- **`L712–L729`**: Restores `NOTIFICATIONS` from Supabase or `LOCAL_NOTIFS_FILE`, filtering valid dicts via a list comprehension and slicing `[:50]` (`1.4`) to cap memory usage at the 50 newest notifications.
- **`L731–L734`**: Prints a startup restoration summary (`[storage] Restored X accounts, Y posts, Z notifications`).

#### 8D. Async Save Wrappers, Startup Call & `lookup_author_avatar` ([main.py](src/main.py#L737-L826))
- **`L737–L766`** (`save_posts_async`): Builds a clean `snapshot` dictionary (`"updated_at": time.time()`, `"posts": [...]` list comprehension, `1.4`), serializes to UTF-8 JSON bytes via `json.dumps(snapshot, ensure_ascii=False).encode("utf-8")` (`4.3` — `ensure_ascii=False` preserves the Philippine Peso sign `₱` and middle-dot `·`), and launches `_upload_json_to_supabase` in a daemon `threading.Thread` (`3.1`).
- **`L769–L784`** (`save_accounts_async`): Snapshots `ACCOUNTS` to JSON bytes and saves on a background daemon thread.
- **`L787–L802`** (`save_notifications_async`): Snapshots `NOTIFICATIONS[:50]` to JSON bytes and saves on a background daemon thread.
- **`L805`** (`load_initial_state()`): Top-level call executed once when Python imports/runs `main.py` so cloud data is warm in memory before the first user connects (`1.1`, `2.1`).
- **`L808–L826`** (`lookup_author_avatar`): Resolves the freshest profile photo for any post or comment dictionary (`1.4`) in 3 priority tiers: (1) live lookup in `ACCOUNTS[email]["avatar_src"]` (`L809–L813`), (2) direct `author_avatar` / `avatar` key on the item (`L814–L816`), or (3) case-insensitive username scan across `ACCOUNTS.values()` (`L817–L825`), returning `None` (`L826`) if the author has no photo.

---

### Section 9: Reusable UI Factory Functions & Decorator/Wrapper Pattern ([main.py](src/main.py#L829-L1075))
**ECE 111 Topics:** `1.3: Operators (**kw, //)`, `1.5: Control Structures`, `2.1: Basic Functions`, `2.2: Advanced Functions (Nested Functions & Lexical Closures)`, `2.3: Decorators (Function Wrapping)`, `3.1: OOP`, `3.2: Inheritance`, `3.3: Polymorphism`, `3.4: Encapsulation`, `3.5: Abstraction`

#### 9A. `pad` & `border_all` ([main.py](src/main.py#L829-L836))
- **`L829–L830`** (`def pad(left=0, top=0, right=0, bottom=0): return ft.Padding(...)`): Concise factory function (`2.1`, `3.5`) with default `0` parameters instantiating an `ft.Padding` object (`3.1`).
- **`L833–L835`** (`def border_all(width, color):`): Instantiates one `ft.BorderSide(width, color)` object (`s`) and passes it to all four sides of an `ft.Border` object (`3.1`, `3.5`).

#### 9B. `avatar` Polymorphic Profile Badge Factory ([main.py](src/main.py#L838-L893))
- **`L838–L845`**: Accepts `size=40`, `icon`, `on_click`, `image_src` (which can polymorphically be `None`, a `str` URL/path, or raw `bytes`!), `name`, and `border_color=ACCENT` (`2.1`, `3.3`).
- **`L846`**: Uses `hasattr(ft, "BoxFit")` reflection (`3.1`) to pick `ft.BoxFit.COVER` or `"cover"`.
- **`L847–L851`**: **Polymorphism (`3.3`)** — if `isinstance(image_src, str)`, resolves it to a same-origin path via `resolve_media_src(..., is_avatar=True)`; if `image_src` is already raw `bytes` (e.g., instant preview right after cropping), passes those `bytes` straight through!
- **`L853–L879`**: 4-branch `if / elif / elif / else` hierarchy (`1.5`) constructing the `inner` `ft.Control` subclass (`3.2: Inheritance`):
  - **`L854–L865`**: Renders circular `ft.Image` (`border_radius=inner_size // 2` using integer floor division `//`, `1.3`) with `gapless_playback=True` and a fallback `error_content=ft.Icon(...)`.
  - **`L866–L873`**: If no photo exists, extracts the user's uppercase first initial (`name.strip()[0].upper()`, `1.4` string indexing) and renders bold `ft.Text`.
  - **`L874–L879`**: Otherwise renders the custom `icon` or default `ft.Icons.PERSON_OUTLINE`.
- **`L881–L892`**: Wraps `inner` inside a circular `ft.Container` (`border_radius=size // 2`, `clip_behavior=ft.ClipBehavior.ANTI_ALIAS`, `ink=bool(on_click)` ripple feedback when clickable) and returns it (`3.1`).

#### 9C. `field` Styled Input Factory with `**kw` ([main.py](src/main.py#L895-L923))
- **`L895–L905`**: Defines standardized dark-surface `TextField` parameters plus arbitrary keyword parameter collector `**kw` (`1.3`, `2.1`).
- **`L906–L922`**: Instantiates `ft.TextField(...)` (`3.1`) with unified colors, `ft.TextStyle(color=MUTED)`, and unpacks `**kw` (`L921`) so callers can forward extra `TextField` attributes (`password=True`, `prefix_icon=...`, `autofocus=True`, `on_change=...`, `ref=...`) without rewriting styling boilerplate (`3.5: Abstraction`).

#### 9D. `loading_pill_btn` — Lexical Closure + Decorator-Style Wrapper ([main.py](src/main.py#L925-L1002))
> [!TIP]
> **Best Oral Defense Example for Module II (`2.2` & `2.3`) and Module III (`3.3` & `3.4`):** `loading_pill_btn` encapsulates private button state (`busy`), wraps any sync or async click function (`_wrapped_click`), and returns a `(btn, set_loading)` tuple!

- **`L925–L932`**: Defines button parameters (`label`, `on_click`, `bgcolor`, `text_color`, `icon`, `loading_label`).
- **`L933`** (`busy = {"active": False}`): Mutable single-key dictionary (`1.4`) stored in the enclosing function scope (`2.2`, `3.4: Encapsulation`) so inner functions can mutate `busy["active"]` to block double-taps.
- **`L935–L947`** (`def _build_idle_row():`): Nested function (`2.2`) building an `ft.Row` containing an optional `ft.Icon` plus bold `ft.Text(label)`.
- **`L949–L968`** (`def _build_busy_row(custom_text: str | None = None):`): Nested function building an `ft.Row` with a spinning `ft.ProgressRing` (`3.1`) and status text (`custom_text or loading_label`).
- **`L970–L980`** (`async def _wrapped_click(e):`): **Decorator / Function Wrapper (`2.3`) & Polymorphism (`3.3`)**:
  - **`L971–L972`**: Ignores extra clicks while `busy["active"]` is `True` (prevents duplicate posts or duplicate signups!).
  - **`L974–L977`**: Inspects `asyncio.iscoroutinefunction(on_click)` at runtime (`3.3`): `await`s async handlers (`do_signin`, `do_signup`, `submit`, `save_profile`) and calls regular synchronous handlers (`filter_by_author`, lambdas) seamlessly!
  - **`L978–L980`**: Catches any unhandled exception (`4.1`) and automatically resets `set_loading(False)` so the spinner never gets stuck forever.
- **`L982–L990`** (`btn = ft.Container(...)`): Instantiates the pill-shaped button container (`height=44, border_radius=22`) wired to `on_click=_wrapped_click`.
- **`L992–L999`** (`def set_loading(is_loading: bool, text: str | None = None):`): Closure controller mutating `busy["active"]`, dimming `btn.opacity` (`0.85 if is_loading else 1.0`), swapping `btn.content` between `_build_busy_row` and `_build_idle_row`, and calling `btn.update()` inside `try/except`.
- **`L1001`** (`return btn, set_loading`): Returns both the UI control object and its closure controller function (`1.4`, `2.2`).

#### 9E. `build_header` & `build_nav` ([main.py](src/main.py#L1004-L1075))
- **`L1004–L1031`** (`build_header`): Creates the top pill search bar via `field(...)` (`L1010–L1022`), pairs it with `avatar_holder` (or a fallback `avatar(...)` via `or`, `L1023`), and returns them in a padded horizontal `ft.Row` (`3.1`, `3.5`).
- **`L1034–L1074`** (`build_nav`):
  - **`L1037–L1044`** (`def nav_icon(...)`): Nested helper (`2.2`) returning an `ft.IconButton` colored `ACCENT` when `active=True` else `MUTED` (`1.3`).
  - **`L1046–L1056`** (`create = ft.Container(...)`): Floating circular `+` action button (`width=52, height=52, border_radius=26`).
  - **`L1057–L1074`**: Returns the `72px`-tall bottom navigation bar `ft.Container` with a `1px` top border (`ft.Border(top=ft.BorderSide(1, NAV_BORDER))`) and `SPACE_AROUND` alignment across Home, Search, `+` Create, Notifications, and Account icons.

---

### Section 10: Post Card Component & Closure-Driven Interactions ([main.py](src/main.py#L1077-L1320))
**ECE 111 Topics:** `1.3: Operators`, `1.4: Data Structures (dict, set, list comprehension)`, `1.5: Control Structures`, `2.2: Advanced Functions (lambdas & closures)`, `3.1: OOP`, `3.4: Encapsulation`

- **`L1077–L1085`** (`def build_post(...)`): Accepts a `post` dict, the user's `liked_ids: set[str]`, and 5 event callback functions (`2.1`, `2.2`).
- **`L1086–L1088`**: Ensures the post has a unique `"id"` (`post.setdefault`), looks up `author_pic` via `lookup_author_avatar(post)`, and computes boolean `has_gmail` (`1.2`).
- **`L1090–L1112`**: Builds `name_row: list[ft.Control]` starting with the author's bold username `ft.Text`, conditionally appending a blue `VERIFIED_ROUNDED` `ft.Icon` (`if has_gmail:`) and an optional lime-green badge `ft.Container` (`if post.get("badge"):`, `1.5`).
- **`L1114`** (`author_tap = (lambda e: on_author_click(post)) if on_author_click else None`): Creates an inline **anonymous `lambda` function** (`2.2`) capturing `post` in its closure so tapping the author's photo or name opens that author's profile.
- **`L1116–L1155`** (`header = ft.Container(...)`): Composes the post card header `ft.Row` containing `avatar(...)` (with a blue ring `GMAIL_BLUE` for verified Gmail authors or `ACCENT` for guests), the clickable author/timestamp column, and the `MORE_HORIZ` (`...`) options `ft.IconButton` (`on_click=(lambda e: on_more(post)) if on_more else None`, `2.2`).
- **`L1157–L1201`** (`image_block`): Resolves `post.get("image_src")` via `resolve_media_src`. If valid (`L1159–L1190`), renders a rounded `210px`-high `ft.Image` with a graceful `"Image unavailable"` `error_content` widget tree (`3.1`); otherwise (`L1191–L1201`) renders a sleek `170px` placeholder container with a microchip icon (`ft.Icons.MEMORY`).
- **`L1203–L1215`** (`labels = ft.Row([... for lbl in post["labels"]], wrap=True)`): Uses a **list comprehension** (`1.4`) to transform every tag string (`"ESP32"`, `"PCB"`) into a styled tag chip `ft.Container` inside a wrapping `ft.Row`.
- **`L1216–L1237`** (`details`): Displays `post["description"]`, the expanding tag row, and bold right-aligned `post["price"]` (`SPACE_BETWEEN`).
- **`L1239–L1264`** (Heart Like Closure — `refresh_like` & `toggle_like`):
  - **`L1239–L1240`**: Instantiates `like_btn = ft.IconButton(...)` and `like_count = ft.Text(...)` (`3.1`).
  - **`L1242–L1248`** (`refresh_like`): Closure checking `Set` membership `pid in liked_ids` (`1.3`, `1.4` — `O(1)` lookup!) and mutating `like_btn.icon` (`FAVORITE` vs `FAVORITE_BORDER`), `icon_color`, and `like_count.value`.
  - **`L1250–L1261`** (`toggle_like(e)`): Closure mutating `liked_ids.discard(pid)` (unlike) or `liked_ids.add(pid)` (like) (`1.4` set methods), clamping `post["likes"]` with `max(0, ...)` so counts never go negative, calling `like_btn.update()` & `like_count.update()` (`3.1` targeted widget refresh without rebuilding the whole screen!), and firing `on_like_changed(post, pid in liked_ids)`.
  - **`L1263–L1264`**: Assigns `like_btn.on_click = toggle_like` and initializes visual state with `refresh_like()`.
- **`L1266–L1290`** (Comments Button & `refresh_comments` Closure): Creates `comment_count = ft.Text(...)` and a nested `refresh_comments()` callback passed into `on_comments(post, refresh_comments)` (`L1282`, `2.2`) so adding a comment inside the bottom sheet updates this exact card's counter live.
- **`L1292–L1304`** (`map_btn`): Clickable location container (`on_click=(lambda e: on_map(post)) if on_map else None`, `2.2`) with `PLACE_OUTLINED` icon and `"Map"` label.
- **`L1306–L1319`** (`actions` & `return ft.Column(...)`): Combines Like, Comments, an expanding spacer `ft.Container(expand=True)`, and Map into the bottom action bar, returning the complete 4-part post card `ft.Column([header, image_block, details, actions], spacing=12)` (`3.1`).

---

### Section 11: `main(page)` Controller — Session State, Async Photo Upload Pipeline, OAuth & Polymorphic `show_sheet` ([main.py](src/main.py#L1322-L1686))
**ECE 111 Topics:** `1.4: Data Structures`, `2.1: Basic Functions (async def)`, `2.2: Advanced Functions (Closures & Higher-Order Factory)`, `3.1: OOP`, `3.2: Inheritance`, `3.3: Polymorphism`, `3.4: Encapsulation`, `4.1–4.2: Exception & File Handling`

#### 11A. Page Configuration & Per-User Encapsulated Session State ([main.py](src/main.py#L1322-L1419))
- **`L1322–L1329`** (`async def main(page: ft.Page):`): Asynchronous per-client session coroutine (`2.1`). Sets attributes on the `page` object (`title`, `theme_mode = ft.ThemeMode.DARK`, `bgcolor`, `padding = 0`, mobile preview dimensions `390×844` on `page.window`) (`3.1`).
- **`L1330–L1340`**: Per-session encapsulated variables (`3.4` — isolated per connected browser/APK user!):
  - `profile` (`dict` holding active `email`, `username`, `location`, `bio`, `avatar_src`),
  - `liked_ids: set[str] = set()` (`1.4`),
  - `search_query = {"value": ""}` (mutable dict box so nested closures can update `"value"`),
  - `search_ref = ft.Ref[ft.TextField]()` (generic object reference pointer to the header `TextField`, `3.1`).
- **`L1342–L1345`**: Instantiates `prefs = ft.SharedPreferences()` (`3.1`, `3.2` subclass of `ft.Service`), registers it via `_attach_service(page, prefs)`, and creates `header_avatar_slot = ft.Container()`.
- **`L1347–L1351`** (`open_account_entry`): Routes signed-in users (`if profile["email"]:`) to `open_profile_settings()` and guests to `open_auth_sheet(initial_mode="signin")` (`1.5`).
- **`L1353–L1362`** (`refresh_header_identity`): Rebuilds `header_avatar_slot.content` with the current user's `avatar(...)` (blue ring when signed into Gmail, coral `ACCENT` when Guest).
- **`L1364–L1382`** (`sync_profile_to_account`): Copies active `profile` fields and `list(liked_ids)` into `ACCOUNTS[email]`, triggers `save_accounts_async()`, and loops over `POSTS` (`L1376–L1380`) updating `author_avatar` and `username` on every post owned by that user so profile edits propagate across the entire feed immediately!
- **`L1384–L1396`** (`async def persist_client_session()`): Saves an HMAC-signed `cl_gmail_session` token into client `SharedPreferences` (`await prefs.set(...)`) when logged in, or removes the token and saves `cl_guest_likes` JSON when signed out (`4.1`, `4.3`).
- **`L1398–L1418`** (`apply_account_to_session` & `reset_to_guest_session`): Loads an account's dictionary from `ACCOUNTS` into the session `profile` and `liked_ids` set (`L1398–L1410`), or resets `profile` and `liked_ids.clear()` back to `"Guest"` (`L1412–L1418`).

#### 11B. Non-Blocking Device Photo Picker & Pillow Upload Pipeline ([main.py](src/main.py#L1421-L1605))
- **`L1421–L1422`** (`post_upload_cb`, `avatar_upload_cb`): Callback dispatch dictionaries (`{"on_progress": None, "on_done": None, "on_error": None}`) connecting the page-level `FilePicker` services to whichever bottom sheet is currently open (`1.4`, `2.2`).
- **`L1424–L1450`** (`async def _process_raw_photo_async(...)`): Fires `on_progress`, offloads CPU-heavy Pillow cropping/compression & Supabase upload onto a worker thread via `await asyncio.to_thread(store_image_bytes, raw_bytes, filename, is_avatar)` (`L1435–L1437`) so the loading spinner animates smoothly, then invokes `on_done` or `on_error` (`4.1`).
- **`L1452–L1472`** (`_finish_upload_from_disk`): Once chunked HTTP upload finishes (`100%`), verifies `local_path` exists, reads `raw_bytes` with `with open(local_path, "rb") as f:` (`4.2`), deletes the raw temporary upload (`os.remove`), and schedules `page.run_task(_process_raw_photo_async, ...)`.
- **`L1474–L1490`** (`_make_upload_progress_handler`): **Higher-order closure factory (`2.2`)** returning an event callback `_handler(e: ft.FilePickerUploadEvent)` bound to `is_avatar` and `binding`. Reports percentage `int(e.progress * 100)%` (`1.2`, `1.3`) while `0.0 <= e.progress < 1.0` (chained comparison operator, `1.3`), and calls `_finish_upload_from_disk` when `e.progress == 1.0`.
- **`L1491–L1526`** (`async def _handle_picked_files(...)`): Handles selected `list[ft.FilePickerFile]` (`1.4`). If `selected.bytes` is already in memory (`L1503`), processes immediately; otherwise generates a signed 5-minute upload URL (`page.get_upload_url(selected.name, expires=300)`) and triggers chunked HTTP upload via `await picker.upload([ft.FilePickerUploadFile(...)])` (`3.1`).
- **`L1528–L1547`**: Connects `on_post_files_picked` and `on_avatar_files_picked` to two `ft.FilePicker` service instances (`post_picker`, `avatar_picker` — `3.1`, `3.2`) and attaches both to `page` via `_attach_service`.
- **`L1549–L1575`** (`fallback_pick_post_photo`, `fallback_pick_avatar_photo`): Async fallback handlers calling `await picker.pick_files(..., with_data=False, cancel_upload_on_window_blur=False)`.
- **`L1577–L1604`** (`make_photo_picker_button`): Factory checking `if hasattr(ft, "PickFiles"):` (`3.1`) to use Flet 1.1.4's client-side `action=ft.PickFiles(...)` (which opens Android/iOS/Browser file dialogs directly on user tap without mobile popup-blocker delays!), falling back to `on_click=fallback_fn`.

#### 11C. Google OAuth Login, PubSub Sync & Polymorphic `show_sheet` ([main.py](src/main.py#L1607-L1686))
- **`L1607–L1645`** (`async def on_oauth_login(e)` & `page.on_login = on_oauth_login`): Handles Google OAuth login events (`2.2`), extracts `email`, `name`, and `picture` from `page.auth.user`, caches and auto-crops the user's Google profile image in a background thread (`L1618–L1622`), merges/creates their record in `ACCOUNTS[email]` (`L1624–L1636`), persists the session, and refreshes the UI.
- **`L1647–L1653`** (`broadcast_sync`): Triggers `save_posts_async()`, `save_notifications_async()`, and broadcasts `"feed_updated"` via `page.pubsub.send_others(...)` so other connected users see new posts/likes/comments in real time!
- **`L1655–L1686`** (`def show_sheet(title_ctrl, body_controls, spacing=10):`):
  - **`L1658–L1664`**: **Subtype Polymorphism (`3.3`)** — checks `isinstance(title_ctrl, ft.Control)`. Callers can pass a plain `str` (like `"Search Components"` or `"Create Post"`, which automatically becomes bold `ft.Text`), OR pass a full composite `ft.Row` widget (like the avatar + verified badge header in `open_user_public_profile` and `open_profile_settings`)!
  - **`L1665–L1669`**: Close button using `on_click=lambda e: page.pop_dialog()` (`2.2`).
  - **`L1674–L1686`**: Wraps `[header, *body_controls]` (using list iterable unpacking `*body_controls`, `1.3`) inside a scrollable `ft.BottomSheet` (`3.1`, `3.2`), displays it with `page.show_dialog(sheet)`, and returns `sheet`.

---

### Section 12: Likes, Public User Profiles, Comments, Maps & Post Ownership ([main.py](src/main.py#L1688-L2123))
**ECE 111 Topics:** `1.3: Operators (* unpacking, slicing)`, `1.4: Data Structures (list comprehensions, generator expressions)`, `1.5: Control Structures`, `2.2: Advanced Functions (lambdas & closures)`, `3.1: OOP`, `3.4: Encapsulation`

- **`L1688–L1712`** (`handle_like_changed(post, liked_now: bool)`): Saves updated `liked_ids` to `ACCOUNTS` (if signed in) or guest `SharedPreferences` (`L1689–L1693`). When `liked_now` is `True` and the liker is not liking their own post (`not is_self`, `L1698–L1699`), inserts a `"category": "personal", "kind": "like"` notification dictionary at index `0` of `NOTIFICATIONS` (`NOTIFICATIONS.insert(0, ...)`, slicing `post["description"][:36]`, `1.4`) and calls `broadcast_sync()`.
- **`L1715–L1831`** (`open_user_public_profile(post)`):
  - **`L1716–L1719`**: If the tapped author is the currently logged-in user, opens their own editable `open_profile_settings()` instead (`1.5`).
  - **`L1721–L1732`**: Looks up the author's account info and filters `POSTS` with a **list comprehension** (`user_posts = [p for p in POSTS if ...]`, `1.4`).
  - **`L1734–L1741`** (`filter_by_author`): Closure setting `search_query["value"] = uname` to filter the main feed to that seller's components.
  - **`L1743–L1782`**: Builds the public profile `header` `ft.Row`, using conditional list unpacking `*( [ft.Icon(...)] if author_email else [] )` (`1.3`) to display the blue verified icon.
  - **`L1784–L1812`**: Builds a 3-column stats bar (`Posts`, `Likes`, `Comments`) using a list comprehension over `[("Posts", len(user_posts)), ("Likes", sum(p.get("likes", 0) for p in user_posts)), ...]` (combining tuple unpacking `for lbl, val in ...` with `sum(...)` generator expressions, `1.4`, `2.2`).
  - **`L1813–L1831`**: Creates `filter_btn` via `loading_pill_btn` and displays the sheet with `show_sheet(header, [...])` (`3.3`).
- **`L1833–L1965`** (`open_comments(post, refresh_post_count)`):
  - **`L1834–L1838`**: Gets/initializes `clist = post.setdefault("comment_list", [])` and creates `title` + `ft.ListView(height=260)`.
  - **`L1840–L1898`** (`render_comments`): Closure rendering comment cards (with live `lookup_author_avatar(c)`) via a list comprehension when `clist` is non-empty, or an empty-state prompt otherwise (`1.3` ternary list).
  - **`L1900–L1944`** (`comment_input` & `add_comment`): Validates non-empty input, appends a new comment `dict` to `clist`, updates `post["comments"] = len(clist)`, pushes a `"category": "personal", "kind": "comment"` notification to the post owner (`if not is_self:`), clears `comment_input.value`, updates the sheet controls, invokes the post card's `refresh_post_count()` callback (`2.2`), and calls `broadcast_sync()`.
  - **`L1945–L1965`**: Binds `on_submit = add_comment` and opens the Comments bottom sheet with a Send `ft.IconButton`.
- **`L1967–L2023`** (`extract_location` & `open_map`):
  - **`L1967–L1973`**: Extracts `post["location"]`, falls back to parsing text after `"·"` in `post["meta"]` (`meta.split("·", 1)[1].strip()`), or defaults to `"Davao City"`.
  - **`L1975–L2023`**: URL-encodes the location with `urllib.parse.quote(place)` (`5.1`) into a Google Maps search URL and opens a `"Component Location"` bottom sheet featuring an `"Open in Google Maps"` `ft.Button(..., url=maps_url)` (`3.1`).
- **`L2025–L2112`** (`open_more(post)`):
  - **`L2026–L2029`**: Computes ownership authorization `can_delete` (`1.3` boolean logic): `True` only if the post was created by a guest (`not post_owner_email`) or `post_owner_email` matches the logged-in user's Gmail (`3.4` access control).
  - **`L2031–L2037`** (`delete_post`): Removes `post` from `POSTS` (`POSTS.remove(post)`), re-renders the feed, closes the dialog, and syncs to cloud.
  - **`L2039–L2068`**: Creates `"View <user>'s Profile"` and `"View Location"` option rows using tuple-expression lambdas `lambda e: (page.pop_dialog(), open_map(post))` (`2.2`, `1.4`).
  - **`L2069–L2112`**: Appends the coral `"Delete Post"` button if `can_delete` is `True`, or a locked `"Owned by ..."` info row (`ft.Icons.LOCK_OUTLINE`) otherwise (`1.5`), and calls `show_sheet`.
- **`L2114–L2123`** (`make_post(p)`): Adapter helper binding `build_post` to the current session's `liked_ids` and action handlers (`2.1`, `3.5`).

---

### Section 13: Feed Rendering, Live PubSub, Search Bottom Sheet & 2-Tab Notifications ([main.py](src/main.py#L2125-L2471))
**ECE 111 Topics:** `1.3: Operators`, `1.4: Data Structures (list/set/tuple)`, `1.5: Control Structures (nested for + break)`, `2.2: Advanced Functions (lambda default-arg capture)`, `3.1: OOP`, `4.1: Exception Handling`

#### 13A. Feed Engine, PubSub & Top Search Handlers ([main.py](src/main.py#L2125-L2205))
- **`L2125–L2129`**: Instantiates the main scrolling `feed = ft.ListView(expand=True, spacing=20, ...)` (`3.1`).
- **`L2131–L2139`** (`matches(post, query)`): Case-insensitive search predicate (`2.1`) returning `True` if `q` is empty or appears (`in`, `1.3`) inside `username`, `description`, `meta`, or `any(q in lbl.lower() for lbl in post.get("labels", []))` (built-in `any()` + generator expression, `2.2`).
- **`L2141–L2181`** (`render_feed`): Filters `POSTS` with `[p for p in POSTS if matches(p, q)]` (`1.4`) and branches (`if / elif / else`, `1.5`) between: (1) `"No posts matching..."`, (2) `"No components posted yet"` onboarding empty state, or (3) `[make_post(p) for p in filtered]`.
- **`L2183–L2191`** (`on_pubsub_message` & `page.pubsub.subscribe`): Subscribes to live server-push events inside `try/except` (`4.1`) so every open browser/APK updates automatically when someone posts or interacts.
- **`L2193–L2205`** (`on_search` & `go_home`): Updates `search_query["value"]` as the user types in the header bar (`on_search`), or clears the active search filter when tapping the Home icon (`go_home`).

#### 13B. `focus_search` — Interactive Search Bottom Sheet ([main.py](src/main.py#L2207-L2326))
- **`L2207–L2230`** (`apply_query`): Closure synchronizing `search_query["value"]`, the top header `search_ref.current`, the live `feed`, and `count_text.value` (with singular/plural ternary `'s' if count != 1 else ''`, `1.3`), avoiding fragile Android background-resume `TextField.focus()` RPC timeouts (`4.1`).
- **`L2232–L2253`**: Computes `initial_count`, builds `count_text`, and creates `sheet_input = field(..., autofocus=True)` with `lambda` handlers for live `on_change` and `on_submit` (`2.2`).
- **`L2255–L2266`**: **Nested `for` loops + `set` deduplication + `break` (`1.4`, `1.5`)** — collects up to 10 unique component tags across `POSTS` using `seen_lower: set[str]` for case-insensitive deduplication and `break`ing out of both inner and outer loops once `len(seen_tags) >= 10`.
- **`L2268–L2294`**: Builds `"Quick Tags"` chips via a list comprehension. Notice **`L2281`** (`on_click=lambda ev, tag=t: apply_query(tag, True)`): binds `tag=t` as a **default parameter on the `lambda`** (`2.1`, `2.2`) to solve Python's classic loop-variable late-binding closure trap so each chip searches its own tag instead of the last tag in the loop!
- **`L2296–L2326`**: Builds `"Clear"` and `"Show Results"` buttons via `loading_pill_btn` and opens `"Search Components"` via `show_sheet` (unpacking `*tag_controls`, `1.3`).

#### 13C. `open_notifications` — 2-Tab Personal vs Global Notifications ([main.py](src/main.py#L2328-L2471))
- **`L2328–L2330`**: Captures current user's normalized `my_email` and `my_name`.
- **`L2332–L2348`** (`_classify(n: dict) -> tuple[str, str]`): Nested classifier (`2.2`) returning `(cat, kind)` — supporting both structured keys (`"category"`, `"kind"`) and backward-compatible text inference (`"global"` / `"upload"` vs `"personal"` / `"like"` or `"comment"`).
- **`L2350–L2364`**: Loops through `NOTIFICATIONS` (`1.5`), routing `"global"` uploads to `global_notifs` and filtering `"personal"` likes/comments so users only see interactions targeted at **their own** `my_email` (or `my_name` for guests) (`3.4` privacy/filtering).
- **`L2366–L2380`**: Picks smart `default_tab`, stores `tab_state = {"tab": default_tab}` (`3.4`), and creates the two tab button containers + `ft.ListView(height=280)`.
- **`L2381–L2425`** (`_render_cards`): Renders empty message if `not entries`, else slices `entries[:25]` (`1.4`), unpacking `for n, kind in entries[:25]:` and assigning distinct icons/colors (`FAVORITE_ROUNDED` coral for likes, `CHAT_BUBBLE_ROUNDED` blue for comments, `CLOUD_UPLOAD_OUTLINED` lime for global uploads).
- **`L2427–L2470`** (`refresh_notif_tabs`, `switch_notif_tab`, `show_sheet`): Toggles active tab styling and swaps `list_view.controls` dynamically when tapping `"For You"` or `"Global Uploads"`.

---

### Section 14: Create Post & Device Photo Upload Sheet ([main.py](src/main.py#L2473-L2716))
**ECE 111 Topics:** `1.3: Operators (nested ternary, * unpacking)`, `1.4: Data Structures (dict, list comprehension)`, `1.5: Control Structures`, `2.1–2.2: Async Closures & Callbacks`, `3.1: OOP`, `3.3: Polymorphism`, `4.1: Exception/State Guards`

- **`L2473–L2485`**: Initializes encapsulated `draft_media = {"src": None, "busy": False}` (`3.4`) and creates 5 `field(...)` inputs (`desc`, `price`, `labels`, `loc` pre-filled with `profile["location"]`, and optional `img_url_field`).
- **`L2487–L2511`**: Creates `upload_spinner` (`ft.ProgressRing`, initially hidden `visible=False`), `upload_note`, `upload_status_row`, `preview_box` (`150px` rounded image preview container), and validation error label `err`.
- **`L2513–L2551`** (`set_progress`, `set_done`, `set_error` + `post_upload_cb` wiring): Three closures bound to `post_upload_cb` (`2.2`). When upload finishes, `set_done` (`L2525–L2540`) sets `preview_box.content = ft.Image(src=raw_bytes if raw_bytes else same_origin_src, ...)` (`3.3: Polymorphism` — rendering raw memory `bytes` immediately for zero-latency preview!).
- **`L2553–L2558`**: Creates `"Upload Photo from Device"` button via `make_photo_picker_button(..., for_avatar=False)`.
- **`L2560–L2636`** (`async def submit(e)`):
  - **`L2561–L2570`**: Validation guards blocking submission if `draft_media["busy"]` is still uploading or if `desc.value` is blank (`1.5`).
  - **`L2572–L2574`**: Activates `set_post_loading(True, "Publishing post...")`.
  - **`L2576–L2588`**: If no device photo was uploaded but an external URL was pasted in `img_url_field`, downloads and caches it off-thread via `await asyncio.to_thread(resolve_media_src, typed_url)` (`3.5`), showing an actionable error message if the link isn't a valid image.
  - **`L2590–L2592`**: Splits comma-separated tags with a **list comprehension** `[t.strip() for t in (labels.value or "").split(",") if t.strip()] or ["Component"]` (`1.3`, `1.4`).
  - **`L2593–L2598`**: Formats Philippine Peso currency (`₱`) automatically using a nested ternary expression (`"Negotiable"` if blank, else prepends `"₱"` unless already typed, `1.3`).
  - **`L2599–L2628`**: Constructs the `new_post` dictionary (`uuid.uuid4().hex`), inserts it at the top of the feed (`POSTS.insert(0, new_post)`), and inserts a `"category": "global", "kind": "upload"` notification into `NOTIFICATIONS`.
  - **`L2629–L2636`**: Detaches `post_upload_cb` callbacks, re-renders the feed, closes the sheet, and calls `broadcast_sync()`.
- **`L2637–L2660`**: Creates `post_btn, set_post_loading = loading_pill_btn(...)` and the `"Posting as ..."` identity preview row.
- **`L2662–L2695`**: Inspects `page.client_user_agent` (`getattr(page, "client_user_agent", "")`) to detect older Android WebView APKs (`is_old_apk`) and conditionally builds an in-app `"Tap to Update Android App (v1.4)"` banner (`1.3`, `1.5`).
- **`L2697–L2715`**: Opens `"Create Post"` via `show_sheet`, unpacking `*old_apk_warning` (`1.3`).

---

### Section 15: Individual Gmail Sign-In & Create Account Sheet ([main.py](src/main.py#L2718-L3038))
**ECE 111 Topics:** `1.3: Operators`, `1.4: Data Structures`, `1.5: Control Structures`, `2.1–2.2: Async Functions & Closures`, `3.1–3.2: OOP & Inheritance (GoogleOAuthProvider)`, `3.4: Encapsulation & Password Security`, `4.1: Exception Handling`

- **`L2718–L2723`**: Initializes `mode_state = {"mode": initial_mode}` (`"signin"` or `"signup"`) and `signup_avatar = {"src": None, "bytes": None, "busy": False}` (`3.4`), plus the two tab toggle containers.
- **`L2726–L2733`**: Sign-In form controls (`si_email`, masked password field `si_pw` with `password=True, can_reveal_password=True`, and `si_err`).
- **`L2736–L2787`**: Sign-Up profile photo picker controls (`su_avatar_preview`, `su_av_spinner`, `su_av_note`, `su_pick_btn`) and 3 closures (`su_av_progress`, `su_av_done`, `su_av_error`) wired to `avatar_upload_cb` so new users see their auto-cropped `1:1` square profile picture before finishing signup!
- **`L2789–L2798`**: Sign-Up text inputs (`su_name`, `su_email`, `su_pw`, `su_loc`, `su_err`).
- **`L2800–L2843`** (`async def do_signin(e)`):
  - **`L2801–L2812`**: Validates `@gmail.com` format via `_is_valid_gmail(raw_email)` and non-empty password (`1.5`).
  - **`L2814–L2826`**: Shows `"Signing into Gmail account..."` spinner and checks `existing = ACCOUNTS.get(raw_email)`.
  - **`L2828–L2836`**: Offloads 120,000-round PBKDF2 hashing (`await asyncio.to_thread(_hash_password, raw_pw, existing.get("salt"))`) and checks `hmac.compare_digest(check_hash, existing.get("pw_hash", ""))` (`3.4`).
  - **`L2838–L2843`**: Applies account to session, persists HMAC token to `SharedPreferences`, refreshes header & feed, and pops the dialog.
- **`L2845–L2910`** (`async def do_signup(e)`):
  - **`L2846–L2877`**: Validates photo crop completion, display name, `_is_valid_gmail(raw_email)`, minimum password length `len(raw_pw) < 6`, and duplicate email check `if raw_email in ACCOUNTS:` (`1.3`, `1.5`).
  - **`L2879–L2888`**: Shows `"Creating your Gmail account..."` spinner and runs nested `_create_account_bg()` in `asyncio.to_thread` to compute PBKDF2 `(salt, pw_hash)` and auto-fetch a Gravatar fallback if no custom photo was chosen.
  - **`L2889–L2910`**: Stores the new account dictionary in `ACCOUNTS[raw_email]`, calls `save_accounts_async()`, signs the user in immediately, clears `avatar_upload_cb`, updates header & feed, closes the sheet, and broadcasts sync.
- **`L2912–L2930`**: Creates `signin_btn` and `signup_btn` via `loading_pill_btn` and binds keyboard Enter (`on_submit = do_signin`).
- **`L2932–L2998`** (`body_holder`, `refresh_tabs`, `switch_mode`): Dynamically switches `body_holder.controls` between the Sign-In view and Create-Account view without opening a second dialog (`1.5`, `3.1`).
- **`L3000–L3025`**: If Google OAuth env vars are configured, defines `async def start_oauth(e)` instantiating `GoogleOAuthProvider(...)` (`3.1`, `3.2`) and calling `await page.login(provider)` inside `try/except` (`4.1`).
- **`L3027–L3037`**: Renders the segmented `tabs_bar` and opens `"Gmail Account"` via `show_sheet`.

---

### Section 16: Profile Settings Sheet, Root `SafeArea` Mount, Session Restore & Server Entry Point ([main.py](src/main.py#L3040-L3334))
**ECE 111 Topics:** `1.1: Basics (__name__ == "__main__")`, `1.4: Data Structures`, `2.1–2.2: Async Functions & Closures`, `3.1: OOP`, `3.3: Polymorphism`, `4.1: Exception Handling`, `4.3: JSON Parsing`

#### 16A. `open_profile_settings` ([main.py](src/main.py#L3040-L3263))
- **`L3040–L3048`**: Filters the current user's own posts (`mine = [p for p in POSTS if ...]`, `1.4`).
- **`L3050–L3072`**: Builds the `72px` profile avatar preview (`sheet_avatar_holder`) and hidden progress spinner row (`av_status_row`).
- **`L3074–L3122`** (`on_av_progress`, `_save_avatar_session`, `on_av_done`, `on_av_error`, `change_photo_btn`): Wires live auto-crop avatar replacement to `avatar_upload_cb`. As soon as a new photo is picked, `on_av_done` updates `profile["avatar_src"]`, propagates it across `ACCOUNTS` and all user posts via `sync_profile_to_account()`, refreshes header + feed, and syncs to cloud!
- **`L3124–L3152`**: Computes live account statistics (`Posts`, total `Likes` received, total `Comments` received) using list comprehension + `sum(...)` generators (`1.4`).
- **`L3154–L3159`**: Editable `Display Name`, `Location`, and multiline `Bio` fields + `profile_err`.
- **`L3161–L3200`** (`save_profile`, `sign_out`, `switch_account`, `save_btn`):
  - `save_profile` (`L3161–L3182`): Validates non-empty display name, shows `"Saving profile..."` spinner, offloads `sync_profile_to_account` to a thread, persists session, refreshes UI, and broadcasts sync.
  - `sign_out` (`L3184–L3190`): Resets to Guest session, clears `SharedPreferences` token, and refreshes UI.
  - `switch_account` (`L3192–L3194`): Closes settings and opens `open_auth_sheet("signin")`.
  - `save_btn` (`L3196–L3200`): Created via `loading_pill_btn`.
- **`L3202–L3263`** (`account_badge`, `header`, `show_sheet`): Renders the verified Gmail account badge with `"Switch"` and `"Sign Out"` `ft.TextButton`s (`3.1`), pairs `sheet_avatar_holder` + `change_photo_btn` in `header`, and passes the `ft.Row` `header` polymorphically into `show_sheet(header, [...])` (`3.3`).

#### 16B. Root UI Tree Mount & Saved Session Restoration ([main.py](src/main.py#L3265-L3318))
- **`L3265–L3266`**: Populates initial header avatar and feed controls before first paint.
- **`L3268–L3292`** (`page.add(ft.SafeArea(...))`): Mounts the root OOP widget hierarchy onto `page` (`3.1`) — an `ft.SafeArea` (respecting Android status/gesture bars) containing a full-height `ft.Column` with `build_header(...)`, `feed`, and `build_nav(...)`.
- **`L3295–L3317`** (Post-Mount Async Session Restore):
  - **`L3297–L3303`**: Reads `"cl_gmail_session"` from client `SharedPreferences`, verifies its HMAC signature with `_verify_session_token(...)`, and if valid and present in `ACCOUNTS`, automatically signs the returning user back in!
  - **`L3304–L3310`**: Otherwise reads `"cl_guest_likes"`, parses it via `json.loads(raw_likes)` (`4.3`), and restores guest liked post IDs into `liked_ids`.
  - **`L3312–L3317`**: Refreshes header + feed if restored, wrapped in `try/except Exception: pass` (`4.1`) so a slow/disconnected mobile resume never crashes the app.

#### 16C. Production Web Server Runner & Module Entry Point ([main.py](src/main.py#L3320-L3334))
- **`L3320–L3330`** (`def run_server():`):
  - **`L3321`**: Reads `PORT` environment variable (set dynamically by Render) and casts to `int`, defaulting to `8550` (`1.2`).
  - **`L3322`**: Starts the 10-minute Render keep-alive background thread (`start_keep_alive()`).
  - **`L3323–L3330`**: Launches `ft.run(main, view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=port, upload_dir=TEMP_UPLOAD_FOLDER, assets_dir=TEMP_UPLOAD_FOLDER)` — passing `main` as a first-class coroutine callback (`2.2`) and serving `TEMP_UPLOAD_FOLDER` as same-origin web assets.
- **`L3333–L3334`** (`if __name__ == "__main__": run_server()`): Classic Python execution guard (`1.1: Basics`, `5.1: Modules`) — runs `run_server()` only when `src/main.py` is executed directly (`python src/main.py`), while allowing other modules (like `feed_ui.py`) to `import main` without auto-starting the web server!

---

## Part 3 — Line-by-Line Study Guide for [feed_ui.py](feed_ui.py) (`L1–L18`) & Packaging

### 3.1 Local Desktop/Dev Launcher ([feed_ui.py](feed_ui.py#L1-L18))
**ECE 111 Topics:** `5.1: Modules and Packages (sys.path & cross-file imports)`, `1.1: Basics (__name__ == "__main__")`, `1.3–1.5: Membership & Conditionals`

- **`L1–L2`** (`import os`, `import sys`): Imports OS path utilities and Python's runtime module-search configuration (`sys.path`) (`5.1`).
- **`L3`**: Blank separator line.
- **`L4`** (`ROOT_DIR = os.path.dirname(os.path.abspath(__file__))`): Computes the project root folder (`C:\Users\Acer\my-flet-app`) (`1.1`, `4.3`).
- **`L5`** (`SRC_DIR = os.path.join(ROOT_DIR, "src")`): Points to the `src/` directory containing `main.py`.
- **`L6–L7`** (`if SRC_DIR not in sys.path: sys.path.insert(0, SRC_DIR)`): Checks list membership (`not in`, `1.3`) and prepends `SRC_DIR` to index `0` of `sys.path` (`1.4` list `.insert`) so Python resolves modules inside `src/` first (`5.1`).
- **`L8`**: Blank separator line.
- **`L9–L11`** (`from main import *`, `import flet as ft`, `from main import TEMP_UPLOAD_FOLDER, main`): Demonstrates three module import styles from **Module V (`5.1`)**: wildcard import, aliased package import (`as ft`), and explicit symbol import (`TEMP_UPLOAD_FOLDER, main`).
- **`L12`**: Blank separator line.
- **`L13–L18`** (`if __name__ == "__main__": ft.run(main, upload_dir=TEMP_UPLOAD_FOLDER, assets_dir=TEMP_UPLOAD_FOLDER)`): Entry-point guard (`1.1`) launching the Flet app in native desktop window mode for local VS Code testing while sharing the exact same `main` coroutine and `TEMP_UPLOAD_FOLDER`!

### 3.2 Virtual Environments & Package Management (`Module V: 5.2`)
- **[requirements.txt](requirements.txt)**: Declares external PyPI packages (`flet>=1.1.2`, `supabase`, `Pillow`) installed via `pip install -r requirements.txt` inside your isolated `.venv` virtual environment (and on Render's build server).
- **[pyproject.toml](pyproject.toml)**: Modern Python project metadata (`name = "my-flet-app"`, `version`, dependencies, and Flet Android APK build settings) used by `uv` / `flet build apk`.

---

## Part 4 — `ECE 111` Capstone Oral Defense Q&A Cheat-Sheet

Use these ready-made answers if **Engr. Denorte** asks how your project applies specific **USeP UVE ECE 111** concepts during your presentation:

1. **"Where are the 4 Pillars of Object-Oriented Programming (`Module III`) in your app?"**
   - **Encapsulation (`3.4`):** Private module locks/caches/helpers prefixed with `_` (`_STORE_LOCK`, `_MEDIA_CACHE`, `_hash_password`, `_upload_json_to_supabase` at `L141–L143`, `L446–L625`) AND per-user session state (`profile`, `liked_ids`, `busy` dict in `loading_pill_btn` at `L933`, `L1330–L1339`) hidden inside lexical closures so one user's session cannot corrupt another user's state.
   - **Abstraction (`3.5`):** Complex multi-step subsystems are hidden behind clean 1-line calls — `store_image_bytes()` (`L302–L324`) hides EXIF rotation, Pillow `256×256` LANCZOS cropping, SHA-256 hashing, local caching, and Supabase backup; `avatar()`, `field()`, `loading_pill_btn()`, and `show_sheet()` abstract complex Flet UI trees.
   - **Inheritance (`3.2`):** Every UI element inherits from Flet's `Control` base class (`Container`, `Row`, `Column`, `Image`, `TextField`, `IconButton`), `BottomSheet` inherits from `DialogControl`, `FilePicker` and `SharedPreferences` inherit from `ft.Service` (`_attach_service` at `L146`), `GoogleOAuthProvider` inherits from `OAuthProvider` (`L3006`), and specific exceptions (`ImportError`, `OSError`) inherit from `Exception`.
   - **Polymorphism (`3.3`):** `show_sheet(title_ctrl, ...)` (`L1658–L1664`) accepts either a `str` or any `ft.Control` subclass via `isinstance`; `avatar()` and `ft.Image(src=...)` (`L847–L856`, `L2529–L2535`) accept either a `str` path/URL or raw `bytes`; and `_wrapped_click` (`L974–L977`) polymorphically executes both `async def` coroutines and regular `def` / `lambda` functions.

2. **"Why did you use a `set` for `liked_ids` (`L1337`), a `dict` for `ACCOUNTS` (`L130`), and a `list` for `POSTS` (`L129`)? (`Module I: 1.4`)"**
   - `POSTS` must stay **ordered** newest-first (`POSTS.insert(0, new_post)` at `L2617`), so a `list` is ideal.
   - `ACCOUNTS` maps unique Gmail addresses to user records (`ACCOUNTS[email]`), giving instant `O(1)` key lookup with a `dict`.
   - `liked_ids` tracks unique post IDs liked by the current user with zero duplicates and instant `O(1)` membership testing (`pid in liked_ids` at `L1243`), making a `set` faster and cleaner than a `list`.

3. **"Where did you use Closures, Lambdas, and Decorator/Wrapper concepts (`Module II: 2.2 & 2.3`)?"**
   - **Decorator-style Wrapper (`2.3`):** `_wrapped_click` inside `loading_pill_btn` (`L970–L980`) wraps any button click function to add double-tap locking (`busy["active"]`), async detection, and automatic error recovery.
   - **Closures (`2.2`):** `toggle_like` & `refresh_like` (`L1242–L1262`) remember each post card's `pid`, `like_btn`, and `like_count`; `_make_upload_progress_handler` (`L1474–L1490`) returns a custom `_handler` closure for post vs avatar uploads.
   - **Lambdas (`2.2`):** Inline event callbacks like `lambda e: page.pop_dialog()` (`L1668`) and `lambda ev, tag=t: apply_query(tag, True)` (`L2281`, using default-argument capture `tag=t` to avoid late-binding bugs in loops).

4. **"How does your app prevent data corruption or crashes (`Module IV: 4.1–4.3`)?"**
   - **Optional Import Resilience (`4.1`):** `try / except ImportError` (`L18–L32`) keeps the app runnable even if optional packages are missing.
   - **Safe File Context Managers (`4.2`):** Every file open uses `with open(...) as f:` so file handles always close cleanly.
   - **Atomic Writes & `finally` Cleanup (`4.1`, `4.3`):** `_upload_json_to_supabase` (`L536–L624`) uses a thread `_STORE_LOCK`, writes to `.tmp` then atomically swaps via `os.replace(...)`, falls back across 5 Supabase Storage upload modes, and guarantees temporary sync file deletion inside a `finally:` block.
