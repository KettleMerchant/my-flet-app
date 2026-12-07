"""
Component Locator - Cloud Feed App built with Flet 1.x + Supabase Storage.

Features:
- Dark-themed Component Locator feed (search, create post, photo upload, likes,
  comments, map/location details, post options, and profile stats).
- Same-origin media cache (`TEMP_UPLOAD_FOLDER` + Supabase Storage backup) so
  every post image, pasted external URL, and profile picture renders reliably
  under Flet Web's `Cross-Origin-Embedder-Policy: require-corp` policy.
- Gmail Account Connections: supports both Google OAuth 2.0 (`GoogleOAuthProvider`
  when `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` are configured) and direct
  Gmail account sign-in/registration backed by Supabase Storage + client session
  persistence (`ft.SharedPreferences`).
- Custom & Gmail Profile Pictures across the header, profile sheet, post cards,
  and comments.
- Render free-tier keep-alive background self-ping every 10 minutes.
"""

import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import shutil
import threading
import time
import urllib.parse
import urllib.request
import uuid
import flet as ft

try:
    from flet.auth.providers import GoogleOAuthProvider
except ImportError:
    GoogleOAuthProvider = None  # type: ignore

try:
    from supabase import create_client, Client
except ImportError:
    create_client = None
    Client = object  # type: ignore

SECRET_KEY = os.environ.setdefault("FLET_SECRET_KEY", "test-tunnel-secret-key-2026")

# ---------- Paths & Cloud Storage ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(TEMP_UPLOAD_FOLDER, exist_ok=True)
LOCAL_POSTS_FILE = os.path.join(BASE_DIR, "posts_data.json")
LOCAL_ACCOUNTS_FILE = os.path.join(BASE_DIR, "accounts_data.json")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
BUCKET_NAME = "uploads"
REMOTE_POSTS_OBJECT = "_feed_posts.json"
REMOTE_SNAPSHOT_DIR = "_feed_snapshots"
REMOTE_ACCOUNTS_OBJECT = "_user_accounts.json"
REMOTE_ACCOUNTS_SNAPSHOT_DIR = "_account_snapshots"

# Optional Google OAuth 2.0 credentials (from Google Cloud Console)
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
PUBLIC_APP_URL = (
    os.environ.get("PUBLIC_APP_URL")
    or os.environ.get("RENDER_EXTERNAL_URL")
    or "https://my-flet-app-djur.onrender.com"
).rstrip("/")

supabase = None
if create_client and SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as ex:
        print(f"[supabase] client init failed: {ex}", flush=True)

# ---------- Keep-alive (prevents Render free tier from sleeping) ----------
KEEP_ALIVE_URL = os.environ.get("KEEP_ALIVE_URL") or os.environ.get(
    "RENDER_EXTERNAL_URL", ""
)
KEEP_ALIVE_INTERVAL = int(os.environ.get("KEEP_ALIVE_INTERVAL", 600))


def _keep_alive_loop(url: str, interval: int):
    while True:
        time.sleep(interval)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "keep-alive"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                print(f"[keep-alive] pinged {url} -> {resp.status}", flush=True)
        except Exception as ex:
            print(f"[keep-alive] ping to {url} failed: {ex}", flush=True)


def start_keep_alive():
    if not KEEP_ALIVE_URL:
        print("[keep-alive] disabled (no RENDER_EXTERNAL_URL / KEEP_ALIVE_URL)")
        return
    threading.Thread(
        target=_keep_alive_loop,
        args=(KEEP_ALIVE_URL, KEEP_ALIVE_INTERVAL),
        daemon=True,
        name="keep-alive",
    ).start()
    print(
        f"[keep-alive] pinging {KEEP_ALIVE_URL} every {KEEP_ALIVE_INTERVAL}s",
        flush=True,
    )


# ---------- Theme ----------
ACCENT = "#FF4D5E"
ON_ACCENT = "#071014"
BG = "#0B0D12"
SURFACE = "#1A1E27"
PLACEHOLDER = "#1E232C"
NAV_BG = "#12151B"
NAV_BORDER = "#232833"
TEXT = "#F2F5F8"
TEXT_BODY = "#E4E9EF"
MUTED = "#A7B0BC"
ICON = "#C4CBD5"
BADGE_BG = "#C6F25A"
BADGE_TEXT = "#101418"
GMAIL_BLUE = "#4285F4"
CENTER = ft.Alignment(0, 0)

POSTS: list[dict] = []
ACCOUNTS: dict[str, dict] = {}
NOTIFICATIONS: list[dict] = []
_STORE_LOCK = threading.Lock()
_MEDIA_LOCK = threading.Lock()


# ---------- Same-Origin Media Engine (fixes COEP / cross-origin image blocks) ----------
def _guess_ext(filename_or_url: str, content_type: str = "") -> str:
    clean_path = urllib.parse.urlparse(filename_or_url).path
    _, ext = os.path.splitext(clean_path)
    ext = ext.lower()
    if ext in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".svg"}:
        return ext
    ct = (content_type or "").split(";")[0].strip().lower()
    mapping = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/gif": ".gif",
        "image/svg+xml": ".svg",
        "image/bmp": ".bmp",
    }
    return mapping.get(ct, ".jpg")


def _upload_media_to_supabase_async(local_path: str, storage_key: str, content_type: str):
    if not supabase or not os.path.exists(local_path):
        return

    def _worker():
        try:
            with open(local_path, "rb") as f:
                supabase.storage.from_(BUCKET_NAME).upload(
                    path=storage_key,
                    file=f,
                    file_options={"content-type": content_type, "upsert": "true"},
                )
        except Exception:
            try:
                with open(local_path, "rb") as f:
                    supabase.storage.from_(BUCKET_NAME).upload(
                        path=storage_key,
                        file=f,
                        file_options={"content-type": content_type},
                    )
            except Exception as ex:
                print(f"[media] supabase backup warning for {storage_key}: {ex}", flush=True)

    threading.Thread(target=_worker, daemon=True).start()


def store_image_bytes(raw_bytes: bytes, original_name: str = "photo.jpg") -> str:
    """Save image bytes locally for same-origin serving and back up to Supabase."""
    content_type = mimetypes.guess_type(original_name)[0] or "image/jpeg"
    ext = _guess_ext(original_name, content_type)
    digest = hashlib.sha256(raw_bytes).hexdigest()[:12]
    storage_key = f"media_{int(time.time())}_{digest}{ext}"
    local_path = os.path.join(TEMP_UPLOAD_FOLDER, storage_key)
    with open(local_path, "wb") as f:
        f.write(raw_bytes)
    _upload_media_to_supabase_async(local_path, storage_key, content_type)
    return f"/{storage_key}"


def cache_external_image(url: str) -> str | None:
    """Download an external image URL to TEMP_UPLOAD_FOLDER so COEP never blocks it."""
    url = (url or "").strip()
    if not url:
        return None

    # Check if this is already one of our own Supabase Storage URLs
    supa_marker = f"/storage/v1/object/public/{BUCKET_NAME}/"
    if supa_marker in url:
        raw_key = urllib.parse.unquote(url.split(supa_marker, 1)[1].split("?", 1)[0])
        safe_key = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(raw_key))
        local_target = os.path.join(TEMP_UPLOAD_FOLDER, safe_key)
        if os.path.exists(local_target) and os.path.getsize(local_target) > 0:
            return f"/{safe_key}"
        if supabase:
            try:
                data = supabase.storage.from_(BUCKET_NAME).download(raw_key)
                if data:
                    with open(local_target, "wb") as f:
                        f.write(data)
                    return f"/{safe_key}"
            except Exception:
                pass

    url_hash = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    with _MEDIA_LOCK:
        for existing in os.listdir(TEMP_UPLOAD_FOLDER):
            if existing.startswith(f"ext_{url_hash}."):
                full_existing = os.path.join(TEMP_UPLOAD_FOLDER, existing)
                if os.path.getsize(full_existing) > 0:
                    return f"/{existing}"

    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
                ),
                "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
            },
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "text/html" in ctype.lower():
                return None
            data = resp.read(10 * 1024 * 1024)
            if not data:
                return None
            ext = _guess_ext(url, ctype)
            filename = f"ext_{url_hash}{ext}"
            local_path = os.path.join(TEMP_UPLOAD_FOLDER, filename)
            with open(local_path, "wb") as f:
                f.write(data)
            _upload_media_to_supabase_async(
                local_path, filename, ctype or "image/jpeg"
            )
            return f"/{filename}"
    except Exception as ex:
        print(f"[media] external fetch failed for {url}: {ex}", flush=True)
        return None


def resolve_media_src(src: str | None) -> str | None:
    """
    Resolve any stored image reference (same-origin `/media_...`, Supabase key,
    Supabase public URL, or external `https://...` URL) into a local same-origin
    asset path served from `TEMP_UPLOAD_FOLDER`.
    """
    if not src or not isinstance(src, str):
        return None
    s = src.strip()
    if not s:
        return None

    if s.startswith("http://") or s.startswith("https://"):
        cached = cache_external_image(s)
        return cached

    key = os.path.basename(s.lstrip("/"))
    if not key:
        return None
    local_path = os.path.join(TEMP_UPLOAD_FOLDER, key)
    if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        return f"/{key}"

    # Restore from Supabase Storage if server restarted and local disk cleared
    if supabase:
        try:
            data = supabase.storage.from_(BUCKET_NAME).download(key)
            if data:
                with open(local_path, "wb") as f:
                    f.write(data)
                return f"/{key}"
        except Exception as ex:
            print(f"[media] restore from supabase failed for {key}: {ex}", flush=True)

    return f"/{key}" if os.path.exists(local_path) else None


def fetch_gravatar_avatar(email: str) -> str | None:
    """Try fetching a real Gravatar profile image for a Gmail address (404 if none)."""
    clean = (email or "").strip().lower()
    if not clean:
        return None
    md5_hex = hashlib.md5(clean.encode("utf-8")).hexdigest()
    grav_url = f"https://www.gravatar.com/avatar/{md5_hex}?s=200&d=404"
    return cache_external_image(grav_url)


# ---------- Account & Session Security Helpers ----------
def _hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt_hex.encode("utf-8"), 120_000
    )
    return salt_hex, dk.hex()


def _make_session_token(email: str) -> str:
    clean = email.strip().lower()
    sig = hmac.new(
        SECRET_KEY.encode("utf-8"), clean.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return f"{clean}|{sig}"


def _verify_session_token(token: str | None) -> str | None:
    if not token or not isinstance(token, str) or "|" not in token:
        return None
    email, sig = token.rsplit("|", 1)
    expected = hmac.new(
        SECRET_KEY.encode("utf-8"), email.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if hmac.compare_digest(sig, expected):
        return email
    return None


def _is_valid_gmail(email: str) -> bool:
    e = (email or "").strip().lower()
    return bool(re.match(r"^[a-z0-9._%+-]+@(gmail\.com|googlemail\.com)$", e))


# ---------- Persistence (Posts & Gmail Accounts) ----------
def _download_json_from_supabase(primary_obj: str, snap_dir: str):
    loaded = None
    if not supabase:
        return None
    try:
        data = supabase.storage.from_(BUCKET_NAME).download(primary_obj)
        if data:
            loaded = json.loads(data.decode("utf-8"))
    except Exception:
        pass

    try:
        items = supabase.storage.from_(BUCKET_NAME).list(snap_dir)
        names = sorted(
            [
                it["name"]
                for it in (items or [])
                if isinstance(it, dict) and it.get("name", "").endswith(".json")
            ],
            reverse=True,
        )
        if names:
            snap_bytes = supabase.storage.from_(BUCKET_NAME).download(
                f"{snap_dir}/{names[0]}"
            )
            if snap_bytes:
                snap_data = json.loads(snap_bytes.decode("utf-8"))
                if loaded is None or (
                    isinstance(snap_data, dict)
                    and isinstance(loaded, dict)
                    and snap_data.get("updated_at", 0) > loaded.get("updated_at", 0)
                ):
                    loaded = snap_data
    except Exception:
        pass
    return loaded


def _upload_json_to_supabase(
    payload_bytes: bytes, local_file: str, primary_obj: str, snap_dir: str
):
    with _STORE_LOCK:
        tmp_local = local_file + ".tmp"
        try:
            with open(tmp_local, "wb") as f:
                f.write(payload_bytes)
            os.replace(tmp_local, local_file)
        except Exception as ex:
            print(f"[storage] local save failed ({local_file}): {ex}", flush=True)

        if not supabase:
            return

        tmp_remote = os.path.join(TEMP_UPLOAD_FOLDER, f"_sync_{uuid.uuid4().hex}.json")
        try:
            with open(tmp_remote, "wb") as f:
                f.write(payload_bytes)
            try:
                with open(tmp_remote, "rb") as f:
                    supabase.storage.from_(BUCKET_NAME).upload(
                        path=primary_obj,
                        file=f,
                        file_options={
                            "content-type": "application/json",
                            "upsert": "true",
                        },
                    )
            except Exception:
                snap_path = f"{snap_dir}/{int(time.time() * 1000)}.json"
                with open(tmp_remote, "rb") as f:
                    supabase.storage.from_(BUCKET_NAME).upload(
                        path=snap_path,
                        file=f,
                        file_options={"content-type": "application/json"},
                    )
        except Exception as ex:
            print(f"[storage] supabase sync warning ({primary_obj}): {ex}", flush=True)
        finally:
            if os.path.exists(tmp_remote):
                try:
                    os.remove(tmp_remote)
                except OSError:
                    pass


def _normalize_posts(raw_list) -> list[dict]:
    if not isinstance(raw_list, list):
        return []
    cleaned = []
    for item in raw_list:
        if not isinstance(item, dict):
            continue
        item.setdefault("id", uuid.uuid4().hex)
        item.setdefault("username", "User")
        item.setdefault("author_email", "")
        item.setdefault("author_avatar", None)
        item.setdefault("meta", "Just now")
        item.setdefault("location", "")
        item.setdefault("badge", None)
        if item.get("image_src"):
            resolved = resolve_media_src(item["image_src"])
            if resolved:
                item["image_src"] = resolved
        else:
            item["image_src"] = None
        if item.get("author_avatar"):
            resolved_av = resolve_media_src(item["author_avatar"])
            if resolved_av:
                item["author_avatar"] = resolved_av
        item.setdefault("description", "")
        item.setdefault("labels", ["Component"])
        item.setdefault("price", "Negotiable")
        item.setdefault("liked", False)
        item.setdefault("likes", 0)
        item.setdefault("comment_list", [])
        for c in item["comment_list"]:
            if isinstance(c, dict) and c.get("avatar"):
                c["avatar"] = resolve_media_src(c["avatar"]) or c["avatar"]
        item["comments"] = len(item["comment_list"])
        cleaned.append(item)
    return cleaned


def load_initial_state():
    global POSTS, ACCOUNTS

    # 1. Accounts
    acc_loaded = _download_json_from_supabase(
        REMOTE_ACCOUNTS_OBJECT, REMOTE_ACCOUNTS_SNAPSHOT_DIR
    )
    if acc_loaded is None and os.path.exists(LOCAL_ACCOUNTS_FILE):
        try:
            with open(LOCAL_ACCOUNTS_FILE, "r", encoding="utf-8") as f:
                acc_loaded = json.load(f)
        except Exception:
            acc_loaded = None
    raw_accounts = (
        acc_loaded.get("accounts", {})
        if isinstance(acc_loaded, dict)
        else {}
    )
    if isinstance(raw_accounts, dict):
        for email_key, info in raw_accounts.items():
            if isinstance(info, dict):
                if info.get("avatar_src"):
                    info["avatar_src"] = (
                        resolve_media_src(info["avatar_src"]) or info["avatar_src"]
                    )
                ACCOUNTS[email_key.lower()] = info

    # 2. Posts
    posts_loaded = _download_json_from_supabase(
        REMOTE_POSTS_OBJECT, REMOTE_SNAPSHOT_DIR
    )
    if posts_loaded is None and os.path.exists(LOCAL_POSTS_FILE):
        try:
            with open(LOCAL_POSTS_FILE, "r", encoding="utf-8") as f:
                posts_loaded = json.load(f)
        except Exception:
            posts_loaded = None

    if isinstance(posts_loaded, dict):
        POSTS = _normalize_posts(posts_loaded.get("posts", []))
    elif isinstance(posts_loaded, list):
        POSTS = _normalize_posts(posts_loaded)
    else:
        POSTS = []


def save_posts_async():
    snapshot = {
        "updated_at": time.time(),
        "posts": [
            {
                "id": p.get("id") or uuid.uuid4().hex,
                "username": p.get("username", "User"),
                "author_email": p.get("author_email", ""),
                "author_avatar": p.get("author_avatar"),
                "meta": p.get("meta", "Just now"),
                "location": p.get("location", ""),
                "badge": p.get("badge"),
                "image_src": p.get("image_src"),
                "description": p.get("description", ""),
                "labels": list(p.get("labels", [])),
                "price": p.get("price", "Negotiable"),
                "liked": False,
                "likes": int(p.get("likes", 0)),
                "comments": len(p.get("comment_list", [])),
                "comment_list": list(p.get("comment_list", [])),
            }
            for p in POSTS
        ],
    }
    payload_bytes = json.dumps(snapshot, ensure_ascii=False).encode("utf-8")
    threading.Thread(
        target=_upload_json_to_supabase,
        args=(payload_bytes, LOCAL_POSTS_FILE, REMOTE_POSTS_OBJECT, REMOTE_SNAPSHOT_DIR),
        daemon=True,
    ).start()


def save_accounts_async():
    snapshot = {
        "updated_at": time.time(),
        "accounts": ACCOUNTS,
    }
    payload_bytes = json.dumps(snapshot, ensure_ascii=False).encode("utf-8")
    threading.Thread(
        target=_upload_json_to_supabase,
        args=(
            payload_bytes,
            LOCAL_ACCOUNTS_FILE,
            REMOTE_ACCOUNTS_OBJECT,
            REMOTE_ACCOUNTS_SNAPSHOT_DIR,
        ),
        daemon=True,
    ).start()


load_initial_state()


def lookup_author_avatar(post_or_comment: dict) -> str | None:
    email = (post_or_comment.get("author_email") or "").strip().lower()
    if email and email in ACCOUNTS:
        av = ACCOUNTS[email].get("avatar_src")
        if av:
            return resolve_media_src(av)
    direct = post_or_comment.get("author_avatar") or post_or_comment.get("avatar")
    if direct:
        return resolve_media_src(direct)
    uname = (
        post_or_comment.get("username") or post_or_comment.get("author") or ""
    ).strip().lower()
    if uname:
        for acc in ACCOUNTS.values():
            if (acc.get("username") or "").strip().lower() == uname and acc.get(
                "avatar_src"
            ):
                return resolve_media_src(acc["avatar_src"])
    return None


# ---------- UI helpers ----------
def pad(left=0, top=0, right=0, bottom=0):
    return ft.Padding(left=left, top=top, right=right, bottom=bottom)


def border_all(width, color):
    s = ft.BorderSide(width, color)
    return ft.Border(left=s, top=s, right=s, bottom=s)


def avatar(
    size=40,
    icon=None,
    on_click=None,
    image_src=None,
    name: str | None = None,
    border_color: str = ACCENT,
):
    fit_cover = ft.BoxFit.COVER if hasattr(ft, "BoxFit") else "cover"
    resolved = resolve_media_src(image_src) if isinstance(image_src, str) else image_src

    inner = None
    if resolved:
        inner = ft.Image(
            src=resolved,
            width=size,
            height=size,
            fit=fit_cover,
            gapless_playback=True,
            error_content=ft.Icon(
                icon or ft.Icons.PERSON_OUTLINE, color=ACCENT, size=max(16, size // 2)
            ),
        )
    elif name and name.strip() and name.strip().lower() != "you":
        initial = name.strip()[0].upper()
        inner = ft.Text(
            initial,
            size=max(13, int(size * 0.42)),
            weight=ft.FontWeight.W_700,
            color=ACCENT,
        )
    elif icon:
        inner = ft.Icon(icon, color=ACCENT, size=max(18, int(size * 0.55)))
    else:
        inner = ft.Icon(
            ft.Icons.PERSON_OUTLINE, color=ACCENT, size=max(18, int(size * 0.52))
        )

    return ft.Container(
        width=size,
        height=size,
        border_radius=size // 2,
        bgcolor=SURFACE,
        border=border_all(2, border_color),
        alignment=CENTER,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        ink=bool(on_click),
        on_click=on_click,
        content=inner,
    )


def field(
    label=None,
    hint="",
    value="",
    multiline=False,
    min_lines=1,
    max_lines=1,
    border_radius=12,
    text_size=14,
    **kw,
):
    return ft.TextField(
        label=label,
        hint_text=hint,
        value=value,
        multiline=multiline,
        min_lines=min_lines,
        max_lines=max_lines,
        filled=True,
        bgcolor=SURFACE,
        border=ft.InputBorder.NONE,
        border_radius=border_radius,
        text_size=text_size,
        color=TEXT,
        label_style=ft.TextStyle(color=MUTED),
        hint_style=ft.TextStyle(color=MUTED),
        **kw,
    )


def pill_btn(label, on_click, bgcolor=ACCENT, text_color=ON_ACCENT, icon=None):
    row_items = []
    if icon:
        row_items.append(ft.Icon(icon, color=text_color, size=18))
    row_items.append(
        ft.Text(label, size=15, weight=ft.FontWeight.W_700, color=text_color)
    )
    return ft.Container(
        height=44,
        border_radius=22,
        bgcolor=bgcolor,
        alignment=CENTER,
        ink=True,
        on_click=on_click,
        content=ft.Row(
            row_items,
            spacing=8,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


# ---------- Header & Navigation ----------
def build_header(
    on_search=None,
    on_profile=None,
    search_ref=None,
    avatar_holder: ft.Container | None = None,
):
    search = field(
        hint="Search components...",
        ref=search_ref,
        prefix_icon=ft.Icons.SEARCH,
        border_radius=22,
        height=44,
        text_size=15,
        text_vertical_align=ft.VerticalAlignment.CENTER,
        content_padding=pad(12, 10, 16, 10),
        expand=True,
        on_change=on_search,
        on_submit=on_search,
    )
    profile_slot = avatar_holder or avatar(44, ft.Icons.PERSON_OUTLINE, on_profile)
    return ft.Container(
        padding=pad(16, 16, 16, 10),
        content=ft.Row(
            [search, profile_slot],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def build_nav(
    on_home=None, on_search=None, on_create=None, on_notifications=None, on_profile=None
):
    def nav_icon(icon, tooltip, on_click, active=False):
        return ft.IconButton(
            icon=icon,
            icon_color=ACCENT if active else MUTED,
            icon_size=26,
            tooltip=tooltip,
            on_click=on_click,
        )

    create = ft.Container(
        width=52,
        height=52,
        border_radius=26,
        bgcolor=ACCENT,
        alignment=CENTER,
        ink=True,
        tooltip="Create post",
        on_click=on_create,
        content=ft.Icon(ft.Icons.ADD, color=ON_ACCENT, size=28),
    )
    return ft.Container(
        height=72,
        bgcolor=NAV_BG,
        border=ft.Border(top=ft.BorderSide(1, NAV_BORDER)),
        content=ft.Row(
            [
                nav_icon(ft.Icons.HOME_OUTLINED, "Home", on_home, active=True),
                nav_icon(ft.Icons.SEARCH, "Search", on_search),
                create,
                nav_icon(
                    ft.Icons.NOTIFICATIONS_NONE, "Notifications", on_notifications
                ),
                nav_icon(ft.Icons.PERSON_OUTLINE, "Profile", on_profile),
            ],
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


# ---------- Post card ----------
def build_post(
    post,
    liked_ids: set[str],
    on_like_changed=None,
    on_map=None,
    on_comments=None,
    on_more=None,
):
    pid = post.setdefault("id", uuid.uuid4().hex)
    is_liked = pid in liked_ids or bool(post.get("liked"))
    if is_liked:
        liked_ids.add(pid)

    author_pic = lookup_author_avatar(post)
    has_gmail = bool((post.get("author_email") or "").strip())

    name_row: list[ft.Control] = [
        ft.Text(post["username"], size=15, weight=ft.FontWeight.W_600, color=TEXT)
    ]
    if has_gmail:
        name_row.append(
            ft.Icon(
                ft.Icons.VERIFIED_ROUNDED,
                color=GMAIL_BLUE,
                size=16,
                tooltip=f'Verified Gmail ({post["author_email"]})',
            )
        )
    if post.get("badge"):
        name_row.append(
            ft.Container(
                bgcolor=BADGE_BG,
                border_radius=10,
                padding=pad(8, 3, 8, 3),
                content=ft.Text(
                    post["badge"], size=11, weight=ft.FontWeight.W_700, color=BADGE_TEXT
                ),
            )
        )

    header = ft.Container(
        padding=pad(16, 0, 16, 0),
        content=ft.Row(
            [
                avatar(
                    40,
                    image_src=author_pic,
                    name=post.get("username"),
                    border_color=GMAIL_BLUE if has_gmail else ACCENT,
                ),
                ft.Column(
                    [
                        ft.Row(
                            name_row,
                            spacing=6,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Text(post["meta"], size=13, color=MUTED),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.IconButton(
                    ft.Icons.MORE_HORIZ,
                    icon_color=MUTED,
                    icon_size=24,
                    tooltip="More options",
                    on_click=(lambda e: on_more(post)) if on_more else None,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    fit_cover = ft.BoxFit.COVER if hasattr(ft, "BoxFit") else "cover"
    display_img = resolve_media_src(post.get("image_src"))
    if display_img:
        post["image_src"] = display_img
        media = ft.Container(
            height=210,
            border_radius=16,
            bgcolor=PLACEHOLDER,
            alignment=CENTER,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Image(
                src=display_img,
                height=210,
                width=1200,
                fit=fit_cover,
                gapless_playback=True,
                error_content=ft.Container(
                    height=210,
                    alignment=CENTER,
                    content=ft.Column(
                        [
                            ft.Icon(
                                ft.Icons.BROKEN_IMAGE_OUTLINED, color=MUTED, size=32
                            ),
                            ft.Text("Image unavailable", size=12, color=MUTED),
                        ],
                        spacing=4,
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            ),
        )
        image_block = ft.Container(padding=pad(16, 0, 16, 0), content=media)
    else:
        image_block = ft.Container(
            padding=pad(16, 0, 16, 0),
            content=ft.Container(
                height=170,
                bgcolor=PLACEHOLDER,
                border_radius=16,
                alignment=CENTER,
                content=ft.Icon(ft.Icons.MEMORY, color=NAV_BORDER, size=36),
            ),
        )

    labels = ft.Row(
        [
            ft.Container(
                bgcolor=SURFACE,
                border_radius=6,
                padding=pad(8, 4, 8, 4),
                content=ft.Text(lbl, size=12, weight=ft.FontWeight.W_600, color=ACCENT),
            )
            for lbl in post["labels"]
        ],
        spacing=6,
        wrap=True,
    )
    details = ft.Container(
        padding=pad(16, 0, 16, 0),
        content=ft.Column(
            [
                ft.Text(post["description"], size=15, color=TEXT_BODY),
                ft.Row(
                    [
                        ft.Container(content=labels, expand=True),
                        ft.Text(
                            post["price"],
                            size=18,
                            weight=ft.FontWeight.W_700,
                            color=TEXT,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=8,
        ),
    )

    like_btn = ft.IconButton(icon_size=24)
    like_count = ft.Text(size=14, weight=ft.FontWeight.W_600)

    def refresh_like():
        liked_now = pid in liked_ids
        color = ACCENT if liked_now else ICON
        like_btn.icon = ft.Icons.FAVORITE if liked_now else ft.Icons.FAVORITE_BORDER
        like_btn.icon_color = color
        like_count.value = str(max(0, int(post.get("likes", 0))))
        like_count.color = color

    def toggle_like(e):
        if pid in liked_ids:
            liked_ids.discard(pid)
            post["likes"] = max(0, int(post.get("likes", 0)) - 1)
        else:
            liked_ids.add(pid)
            post["likes"] = max(0, int(post.get("likes", 0))) + 1
        refresh_like()
        like_btn.update()
        like_count.update()
        if on_like_changed:
            on_like_changed(post, pid in liked_ids)

    like_btn.on_click = toggle_like
    refresh_like()

    comment_count = ft.Text(
        str(post["comments"]), size=14, weight=ft.FontWeight.W_600, color=ICON
    )

    def refresh_comments():
        comment_count.value = str(post["comments"])
        comment_count.update()

    comments = ft.Row(
        [
            ft.IconButton(
                ft.Icons.CHAT_BUBBLE_OUTLINE,
                icon_color=ICON,
                icon_size=24,
                tooltip="Comments",
                on_click=(
                    (lambda e: on_comments(post, refresh_comments))
                    if on_comments
                    else None
                ),
            ),
            comment_count,
        ],
        spacing=0,
    )

    map_btn = ft.Container(
        ink=True,
        border_radius=8,
        padding=pad(8, 8, 8, 8),
        on_click=(lambda e: on_map(post)) if on_map else None,
        content=ft.Row(
            [
                ft.Icon(ft.Icons.PLACE_OUTLINED, color=ICON, size=24),
                ft.Text("Map", size=14, weight=ft.FontWeight.W_600, color=ICON),
            ],
            spacing=6,
        ),
    )

    actions = ft.Container(
        padding=pad(8, 0, 8, 0),
        content=ft.Row(
            [
                ft.Row([like_btn, like_count], spacing=0),
                comments,
                ft.Container(expand=True),
                map_btn,
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )
    return ft.Column([header, image_block, details, actions], spacing=12)


# ---------- App ----------
async def main(page: ft.Page):
    page.title = "Component Locator"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG
    page.padding = 0
    page.window.width = 390
    page.window.height = 844

    profile = {
        "email": "",
        "username": "You",
        "location": "Davao City",
        "bio": "Component hunter & builder",
        "avatar_src": None,
    }
    liked_ids: set[str] = set()
    search_query = {"value": ""}
    search_ref = ft.Ref[ft.TextField]()

    # Persistent browser/APK session storage
    prefs = ft.SharedPreferences()
    if prefs not in page.services:
        page.services.append(prefs)

    # Header avatar slot & Gmail status bar that update live when signing in / changing photo
    header_avatar_slot = ft.Container()
    gmail_bar_slot = ft.Container()

    def refresh_header_identity():
        is_connected = bool(profile["email"])
        header_avatar_slot.content = avatar(
            44,
            icon=ft.Icons.PERSON_OUTLINE,
            on_click=open_profile,
            image_src=profile["avatar_src"],
            name=profile["username"],
            border_color=GMAIL_BLUE if is_connected else ACCENT,
        )
        if is_connected:
            gmail_bar_slot.content = ft.Container(
                padding=pad(16, 0, 16, 8),
                content=ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(12, 7, 12, 7),
                    ink=True,
                    on_click=open_profile,
                    content=ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.VERIFIED_ROUNDED, color=GMAIL_BLUE, size=16
                            ),
                            ft.Text(
                                f'Connected as {profile["email"]}',
                                size=12,
                                color=TEXT_BODY,
                                expand=True,
                            ),
                            ft.Text(
                                "Profile",
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=ACCENT,
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            )
        else:
            gmail_bar_slot.content = ft.Container(
                padding=pad(16, 0, 16, 8),
                content=ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(12, 8, 12, 8),
                    ink=True,
                    on_click=open_profile,
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.MAIL_OUTLINE, color=GMAIL_BLUE, size=18),
                            ft.Text(
                                "Connect your Gmail account & profile photo",
                                size=12,
                                color=TEXT_BODY,
                                expand=True,
                            ),
                            ft.Text(
                                "Connect",
                                size=12,
                                weight=ft.FontWeight.W_700,
                                color=GMAIL_BLUE,
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            )

    def sync_profile_to_account():
        email = (profile["email"] or "").strip().lower()
        if email and email in ACCOUNTS:
            ACCOUNTS[email]["username"] = profile["username"]
            ACCOUNTS[email]["location"] = profile["location"]
            ACCOUNTS[email]["bio"] = profile["bio"]
            ACCOUNTS[email]["avatar_src"] = profile["avatar_src"]
            save_accounts_async()

        # Propagate updated avatar & username to user's posts
        changed_posts = False
        if email:
            for p in POSTS:
                if (p.get("author_email") or "").strip().lower() == email:
                    p["author_avatar"] = profile["avatar_src"]
                    p["username"] = profile["username"]
                    changed_posts = True
        if changed_posts:
            save_posts_async()

    async def persist_client_session():
        try:
            if profile["email"]:
                await prefs.set(
                    "cl_gmail_session", _make_session_token(profile["email"])
                )
            else:
                await prefs.remove("cl_gmail_session")
            await prefs.set(
                "cl_guest_profile",
                json.dumps(
                    {
                        "username": profile["username"],
                        "location": profile["location"],
                        "bio": profile["bio"],
                        "avatar_src": profile["avatar_src"],
                    }
                ),
            )
        except Exception:
            pass

    def apply_account_to_session(email: str):
        clean = email.strip().lower()
        acc = ACCOUNTS.get(clean, {})
        profile["email"] = clean
        profile["username"] = acc.get("username") or clean.split("@")[0]
        profile["location"] = acc.get("location") or profile["location"] or "Davao City"
        profile["bio"] = acc.get("bio") or profile["bio"]
        if acc.get("avatar_src"):
            profile["avatar_src"] = (
                resolve_media_src(acc["avatar_src"]) or acc["avatar_src"]
            )

    # ---------- Dedicated File Pickers (1. Post Image, 2. Profile Avatar) ----------
    post_upload_cb = {"on_progress": None, "on_done": None, "on_error": None}
    avatar_upload_cb = {"on_progress": None, "on_done": None, "on_error": None}

    def _finish_upload_from_disk(filename: str, binding: dict):
        local_path = os.path.join(TEMP_UPLOAD_FOLDER, filename)
        if not os.path.exists(local_path):
            err_cb = binding.get("on_error")
            if err_cb:
                err_cb("Uploaded file was not received by server.")
            return
        try:
            with open(local_path, "rb") as f:
                raw_bytes = f.read()
            try:
                os.remove(local_path)
            except OSError:
                pass
            same_origin_url = store_image_bytes(raw_bytes, filename)
            done_cb = binding.get("on_done")
            if done_cb:
                done_cb(same_origin_url, raw_bytes, f"Photo ready: {filename}")
        except Exception as ex:
            err_cb = binding.get("on_error")
            if err_cb:
                err_cb(f"Image processing failed: {ex}")

    def _make_upload_progress_handler(binding: dict):
        def _handler(e: ft.FilePickerUploadEvent):
            if e.error:
                cb = binding.get("on_error")
                if cb:
                    cb(f"Upload failed: {e.error}")
                return
            if e.progress is not None and 0.0 <= e.progress < 1.0:
                cb = binding.get("on_progress")
                if cb:
                    cb(f"Uploading {e.file_name}... {int(e.progress * 100)}%")
                return
            if e.progress == 1.0:
                _finish_upload_from_disk(e.file_name, binding)

        return _handler

    async def _handle_picked_files(
        files: list[ft.FilePickerFile], picker: ft.FilePicker, binding: dict
    ):
        if not files:
            cb = binding.get("on_progress")
            if cb:
                cb("No photo selected.")
            return
        selected = files[0]
        # Fast path: `with_data=True` delivers bytes directly in one step!
        if selected.bytes:
            cb = binding.get("on_progress")
            if cb:
                cb("Saving photo...")
            try:
                same_origin_url = store_image_bytes(selected.bytes, selected.name)
                done_cb = binding.get("on_done")
                if done_cb:
                    done_cb(
                        same_origin_url,
                        selected.bytes,
                        f"Photo uploaded: {selected.name}",
                    )
            except Exception as ex:
                err_cb = binding.get("on_error")
                if err_cb:
                    err_cb(f"Failed to save photo: {ex}")
            return

        # Fallback streaming upload path if bytes were not embedded
        cb = binding.get("on_progress")
        if cb:
            cb(f"Uploading {selected.name}...")
        upload_url = page.get_upload_url(selected.name, expires=300)
        await picker.upload(
            [
                ft.FilePickerUploadFile(
                    id=selected.id,
                    name=selected.name,
                    upload_url=upload_url,
                )
            ]
        )

    async def on_post_files_picked(e: ft.FilePickerResultEvent):
        await _handle_picked_files(e.files, post_picker, post_upload_cb)

    async def on_avatar_files_picked(e: ft.FilePickerResultEvent):
        await _handle_picked_files(e.files, avatar_picker, avatar_upload_cb)

    post_picker = ft.FilePicker(
        on_result=on_post_files_picked,
        on_upload=_make_upload_progress_handler(post_upload_cb),
    )
    avatar_picker = ft.FilePicker(
        on_result=on_avatar_files_picked,
        on_upload=_make_upload_progress_handler(avatar_upload_cb),
    )
    for pk in (post_picker, avatar_picker):
        if pk not in page.services:
            page.services.append(pk)

    async def fallback_pick_post_photo(e):
        files = await post_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.IMAGE,
            with_data=True,
            compression_quality=80,
            cancel_upload_on_window_blur=False,
        )
        await _handle_picked_files(files, post_picker, post_upload_cb)

    async def fallback_pick_avatar_photo(e):
        files = await avatar_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.IMAGE,
            with_data=True,
            compression_quality=80,
            cancel_upload_on_window_blur=False,
        )
        await _handle_picked_files(files, avatar_picker, avatar_upload_cb)

    # ---------- Google OAuth 2.0 callback handler ----------
    async def on_oauth_login(e):
        if getattr(e, "error", ""):
            return
        if not page.auth or not page.auth.user:
            return
        u = page.auth.user
        email = (u.get("email") or "").strip().lower()
        if not email:
            return
        g_name = (u.get("name") or email.split("@")[0]).strip()
        g_pic_raw = (u.get("picture") or "").strip()
        cached_pic = cache_external_image(g_pic_raw) if g_pic_raw else None

        existing = ACCOUNTS.get(email, {})
        ACCOUNTS[email] = {
            "email": email,
            "username": existing.get("username") or g_name,
            "location": existing.get("location") or profile["location"] or "Davao City",
            "bio": existing.get("bio") or profile["bio"],
            "avatar_src": existing.get("avatar_src") or cached_pic,
            "salt": existing.get("salt", ""),
            "pw_hash": existing.get("pw_hash", ""),
            "oauth_provider": "google",
        }
        save_accounts_async()
        apply_account_to_session(email)
        sync_profile_to_account()
        await persist_client_session()
        refresh_header_identity()
        render_feed()
        page.update()

    page.on_login = on_oauth_login

    def broadcast_sync():
        save_posts_async()
        try:
            page.pubsub.send_others("feed_updated")
        except Exception:
            pass

    def show_sheet(title_ctrl, body_controls, spacing=10):
        header = ft.Row(
            [
                (
                    title_ctrl
                    if isinstance(title_ctrl, ft.Control)
                    else ft.Text(
                        title_ctrl, size=16, weight=ft.FontWeight.W_700, color=TEXT
                    )
                ),
                ft.IconButton(
                    ft.Icons.CLOSE,
                    icon_color=MUTED,
                    on_click=lambda e: page.pop_dialog(),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        sheet = ft.BottomSheet(
            bgcolor=NAV_BG,
            show_drag_handle=True,
            scrollable=True,
            content=ft.Container(
                padding=pad(16, 4, 16, 16),
                content=ft.Column(
                    [header, *body_controls], spacing=spacing, tight=True
                ),
            ),
        )
        page.show_dialog(sheet)
        return sheet

    def handle_like_changed(post, liked_now: bool):
        if liked_now:
            NOTIFICATIONS.insert(
                0,
                {
                    "text": f'{profile["username"]} liked "{post["description"][:36]}"',
                    "meta": "Just now",
                },
            )
        broadcast_sync()

    def open_comments(post, refresh_post_count):
        clist = post.setdefault("comment_list", [])
        title = ft.Text(
            f"Comments ({len(clist)})", size=16, weight=ft.FontWeight.W_700, color=TEXT
        )
        view = ft.ListView(height=260, spacing=10)

        def render_comments():
            title.value = f"Comments ({len(clist)})"
            view.controls = (
                [
                    ft.Container(
                        bgcolor=SURFACE,
                        border_radius=12,
                        padding=pad(12, 10, 12, 10),
                        content=ft.Row(
                            [
                                avatar(
                                    32,
                                    image_src=lookup_author_avatar(c),
                                    name=c.get("author"),
                                    border_color=(
                                        GMAIL_BLUE if c.get("author_email") else ACCENT
                                    ),
                                ),
                                ft.Column(
                                    [
                                        ft.Row(
                                            [
                                                ft.Text(
                                                    c["author"],
                                                    size=13,
                                                    weight=ft.FontWeight.W_600,
                                                    color=TEXT,
                                                ),
                                                ft.Text(
                                                    c["meta"], size=12, color=MUTED
                                                ),
                                            ],
                                            spacing=8,
                                        ),
                                        ft.Text(c["text"], size=14, color=TEXT_BODY),
                                    ],
                                    spacing=3,
                                    expand=True,
                                ),
                            ],
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.START,
                        ),
                    )
                    for c in clist
                ]
                if clist
                else [
                    ft.Container(
                        padding=pad(0, 24, 0, 24),
                        alignment=CENTER,
                        content=ft.Text(
                            "No comments yet. Be the first to comment!",
                            size=13,
                            color=MUTED,
                        ),
                    )
                ]
            )

        comment_input = field(
            hint="Write a comment...",
            border_radius=20,
            content_padding=pad(14, 0, 14, 0),
            expand=True,
        )

        def add_comment(e):
            text = (comment_input.value or "").strip()
            if not text:
                return
            clist.append(
                {
                    "author": profile["username"],
                    "author_email": profile["email"],
                    "avatar": profile["avatar_src"],
                    "meta": "Just now",
                    "text": text,
                }
            )
            post["comments"] = len(clist)
            NOTIFICATIONS.insert(
                0,
                {
                    "text": f'{profile["username"]} commented: "{text[:40]}"',
                    "meta": "Just now",
                },
            )
            comment_input.value = ""
            render_comments()
            title.update()
            view.update()
            comment_input.update()
            refresh_post_count()
            broadcast_sync()

        comment_input.on_submit = add_comment
        render_comments()
        show_sheet(
            title,
            [
                view,
                ft.Row(
                    [
                        comment_input,
                        ft.IconButton(
                            ft.Icons.SEND_ROUNDED,
                            icon_color=ACCENT,
                            tooltip="Send",
                            on_click=add_comment,
                        ),
                    ],
                    spacing=8,
                ),
            ],
            spacing=12,
        )

    def extract_location(post) -> str:
        if post.get("location"):
            return post["location"]
        meta = post.get("meta", "")
        if "·" in meta:
            return meta.split("·", 1)[1].strip()
        return "Davao City"

    def open_map(post):
        place = extract_location(post)
        maps_url = (
            "https://www.google.com/maps/search/?api=1&query="
            + urllib.parse.quote(place)
        )
        show_sheet(
            "Component Location",
            [
                ft.Container(
                    bgcolor=SURFACE,
                    border_radius=14,
                    padding=pad(16, 16, 16, 16),
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.PLACE, color=ACCENT, size=30),
                            ft.Column(
                                [
                                    ft.Text(
                                        place,
                                        size=16,
                                        weight=ft.FontWeight.W_700,
                                        color=TEXT,
                                    ),
                                    ft.Text(
                                        f'Posted by {post.get("username", "User")} · {post.get("price", "")}',
                                        size=13,
                                        color=MUTED,
                                    ),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                    ),
                ),
                ft.Button(
                    content="Open in Google Maps",
                    icon=ft.Icons.MAP_OUTLINED,
                    bgcolor=ACCENT,
                    color=ON_ACCENT,
                    icon_color=ON_ACCENT,
                    height=44,
                    url=maps_url,
                ),
            ],
            spacing=12,
        )

    def open_more(post):
        post_owner_email = (post.get("author_email") or "").strip().lower()
        can_delete = (not post_owner_email) or (
            post_owner_email == (profile["email"] or "").strip().lower()
        )

        def delete_post(e):
            if post in POSTS:
                POSTS.remove(post)
            render_feed()
            feed.update()
            page.pop_dialog()
            broadcast_sync()

        option_controls: list[ft.Control] = [
            ft.Container(
                bgcolor=SURFACE,
                border_radius=12,
                padding=pad(14, 12, 14, 12),
                ink=True,
                on_click=lambda e: (page.pop_dialog(), open_map(post)),
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.PLACE_OUTLINED, color=TEXT, size=22),
                        ft.Text("View Location", size=14, color=TEXT),
                    ],
                    spacing=12,
                ),
            )
        ]
        if can_delete:
            option_controls.append(
                ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(14, 12, 14, 12),
                    ink=True,
                    on_click=delete_post,
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.DELETE_OUTLINE, color=ACCENT, size=22),
                            ft.Text(
                                "Delete Post",
                                size=14,
                                weight=ft.FontWeight.W_600,
                                color=ACCENT,
                            ),
                        ],
                        spacing=12,
                    ),
                )
            )
        else:
            option_controls.append(
                ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(14, 12, 14, 12),
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.LOCK_OUTLINE, color=MUTED, size=20),
                            ft.Text(
                                f"Posted by verified Gmail user ({post['username']})",
                                size=13,
                                color=MUTED,
                                expand=True,
                            ),
                        ],
                        spacing=10,
                    ),
                )
            )

        show_sheet("Post Options", option_controls, spacing=10)

    def make_post(p):
        return build_post(
            p,
            liked_ids=liked_ids,
            on_like_changed=handle_like_changed,
            on_map=open_map,
            on_comments=open_comments,
            on_more=open_more,
        )

    feed = ft.ListView(
        expand=True,
        spacing=20,
        padding=pad(0, 4, 0, 16),
    )

    def matches(post, query):
        q = query.strip().lower()
        return (
            not q
            or q in post.get("username", "").lower()
            or q in post.get("description", "").lower()
            or q in post.get("meta", "").lower()
            or any(q in lbl.lower() for lbl in post.get("labels", []))
        )

    def render_feed():
        q = search_query["value"]
        filtered = [p for p in POSTS if matches(p, q)]
        if q.strip() and not filtered:
            feed.controls = [
                ft.Container(
                    padding=pad(16, 48, 16, 48),
                    alignment=CENTER,
                    content=ft.Text(
                        f'No posts matching "{q.strip()}".', size=14, color=MUTED
                    ),
                )
            ]
        elif not POSTS:
            feed.controls = [
                ft.Container(
                    padding=pad(24, 64, 24, 64),
                    alignment=CENTER,
                    content=ft.Column(
                        [
                            ft.Icon(ft.Icons.MEMORY, color=MUTED, size=44),
                            ft.Text(
                                "No components posted yet",
                                size=16,
                                weight=ft.FontWeight.W_600,
                                color=TEXT,
                            ),
                            ft.Text(
                                "Tap the + button below to share a component photo, price, and location.",
                                size=13,
                                color=MUTED,
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                        spacing=8,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                )
            ]
        else:
            feed.controls = [make_post(p) for p in filtered]

    def on_pubsub_message(msg):
        if msg == "feed_updated":
            render_feed()
            page.update()

    try:
        page.pubsub.subscribe(on_pubsub_message)
    except Exception:
        pass

    def on_search(e):
        search_query["value"] = e.control.value or ""
        render_feed()
        feed.update()

    def go_home(e):
        if search_query["value"]:
            search_query["value"] = ""
            if search_ref.current:
                search_ref.current.value = ""
                search_ref.current.update()
            render_feed()
            feed.update()

    async def focus_search(e):
        if search_ref.current:
            await search_ref.current.focus()

    def open_notifications(e):
        items = (
            [
                ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(12, 10, 12, 10),
                    content=ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED,
                                color=ACCENT,
                                size=20,
                            ),
                            ft.Column(
                                [
                                    ft.Text(n["text"], size=13, color=TEXT_BODY),
                                    ft.Text(n["meta"], size=11, color=MUTED),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                        ],
                        spacing=10,
                    ),
                )
                for n in NOTIFICATIONS[:20]
            ]
            if NOTIFICATIONS
            else [
                ft.Container(
                    padding=pad(0, 28, 0, 28),
                    alignment=CENTER,
                    content=ft.Text("No notifications yet.", size=13, color=MUTED),
                )
            ]
        )
        show_sheet(
            "Notifications", [ft.ListView(controls=items, height=240, spacing=8)]
        )

    # ---------- Create Post Sheet (with guaranteed same-origin photo preview & post) ----------
    def open_create_post(e):
        draft_media = {"src": None, "busy": False}
        desc = field(
            "Description",
            "Describe the component...",
            multiline=True,
            min_lines=3,
            max_lines=5,
        )
        price = field("Price", "e.g. 1,500")
        labels = field("Tags (comma-separated)", "e.g. Resistor, ESP32, MOSFET")
        loc = field("Location", value=profile["location"])
        img_url_field = field("Or paste external Image URL (optional)", "https://...")
        upload_note = ft.Text(
            "Select a photo from your device or paste an image link",
            size=12,
            color=MUTED,
        )
        fit_cover = ft.BoxFit.COVER if hasattr(ft, "BoxFit") else "cover"
        preview_box = ft.Container(
            height=150,
            border_radius=12,
            bgcolor=PLACEHOLDER,
            alignment=CENTER,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            visible=False,
        )
        err = ft.Text("", size=12, color=ACCENT, visible=False)

        def set_progress(msg: str):
            draft_media["busy"] = msg.startswith("Uploading") or msg.startswith(
                "Saving"
            )
            upload_note.value = msg
            upload_note.color = MUTED
            page.update()

        def set_done(same_origin_src: str, raw_bytes: bytes | None, msg: str):
            draft_media["busy"] = False
            draft_media["src"] = same_origin_src
            preview_box.content = ft.Image(
                src=raw_bytes if raw_bytes else same_origin_src,
                height=150,
                width=1000,
                fit=fit_cover,
                gapless_playback=True,
            )
            preview_box.visible = True
            upload_note.value = msg
            upload_note.color = BADGE_BG
            err.visible = False
            page.update()

        def set_error(msg: str):
            draft_media["busy"] = False
            upload_note.value = msg
            upload_note.color = ACCENT
            page.update()

        post_upload_cb["on_progress"] = set_progress
        post_upload_cb["on_done"] = set_done
        post_upload_cb["on_error"] = set_error

        if hasattr(ft, "PickFiles"):
            pick_btn = ft.Button(
                content="Upload Photo from Device",
                icon=ft.Icons.ADD_A_PHOTO_OUTLINED,
                bgcolor=SURFACE,
                color=TEXT,
                icon_color=ACCENT,
                height=44,
                action=ft.PickFiles(
                    post_picker,
                    allow_multiple=False,
                    file_type=ft.FilePickerFileType.IMAGE,
                    with_data=True,
                    compression_quality=80,
                    cancel_upload_on_window_blur=False,
                ),
            )
        else:
            pick_btn = ft.Button(
                content="Upload Photo from Device",
                icon=ft.Icons.ADD_A_PHOTO_OUTLINED,
                bgcolor=SURFACE,
                color=TEXT,
                icon_color=ACCENT,
                height=44,
                on_click=fallback_pick_post_photo,
            )

        def submit(e):
            if draft_media["busy"]:
                err.value = "Please wait a moment for the photo upload to finish."
                err.visible = True
                err.update()
                return
            text = (desc.value or "").strip()
            if not text:
                err.value, err.visible = "Please enter a description.", True
                err.update()
                return

            final_image_src = draft_media["src"]
            typed_url = (img_url_field.value or "").strip()
            if not final_image_src and typed_url:
                resolved_typed = resolve_media_src(typed_url)
                if not resolved_typed:
                    err.value = (
                        "Could not load that image URL. Try uploading the photo directly."
                    )
                    err.visible = True
                    err.update()
                    return
                final_image_src = resolved_typed

            tags = [
                t.strip() for t in (labels.value or "").split(",") if t.strip()
            ] or ["Component"]
            raw_price = (price.value or "").strip()
            formatted_price = (
                (raw_price if raw_price.startswith("₱") else f"₱{raw_price}")
                if raw_price
                else "Negotiable"
            )
            place = (loc.value or "").strip()
            new_post = {
                "id": uuid.uuid4().hex,
                "username": profile["username"],
                "author_email": profile["email"],
                "author_avatar": profile["avatar_src"],
                "meta": f"Just now · {place}" if place else "Just now",
                "location": place,
                "badge": None,
                "image_src": final_image_src,
                "description": text,
                "labels": tags,
                "price": formatted_price,
                "liked": False,
                "likes": 0,
                "comments": 0,
                "comment_list": [],
            }
            POSTS.insert(0, new_post)
            NOTIFICATIONS.insert(
                0,
                {
                    "text": f'{profile["username"]} posted "{text[:36]}" ({formatted_price})',
                    "meta": "Just now",
                },
            )
            post_upload_cb["on_progress"] = None
            post_upload_cb["on_done"] = None
            post_upload_cb["on_error"] = None
            render_feed()
            feed.update()
            page.pop_dialog()
            broadcast_sync()

        show_sheet(
            "Create Post",
            [
                desc,
                ft.Row(
                    [ft.Container(price, expand=True), ft.Container(loc, expand=True)],
                    spacing=10,
                ),
                labels,
                ft.Row([ft.Container(pick_btn, expand=True)]),
                upload_note,
                preview_box,
                img_url_field,
                err,
                pill_btn("Post", submit),
            ],
        )

    # ---------- Profile, Profile Picture & Gmail Account Connection Sheet ----------
    def open_profile(e=None):
        mine = [
            p
            for p in POSTS
            if (
                profile["email"]
                and (p.get("author_email") or "").lower() == profile["email"].lower()
            )
            or (not profile["email"] and p.get("username") == profile["username"])
        ]

        sheet_avatar_holder = ft.Container(
            content=avatar(
                68,
                image_src=profile["avatar_src"],
                name=profile["username"],
                border_color=GMAIL_BLUE if profile["email"] else ACCENT,
            )
        )
        avatar_status = ft.Text(
            "Tap below to upload a custom profile picture", size=12, color=MUTED
        )

        def on_av_progress(msg: str):
            avatar_status.value = msg
            avatar_status.color = MUTED
            page.update()

        async def _save_avatar_session():
            await persist_client_session()

        def on_av_done(same_origin_src: str, raw_bytes: bytes | None, msg: str):
            profile["avatar_src"] = same_origin_src
            sync_profile_to_account()
            sheet_avatar_holder.content = avatar(
                68,
                image_src=raw_bytes if raw_bytes else same_origin_src,
                name=profile["username"],
                border_color=GMAIL_BLUE if profile["email"] else ACCENT,
            )
            avatar_status.value = "Profile picture updated!"
            avatar_status.color = BADGE_BG
            refresh_header_identity()
            render_feed()
            page.run_task(_save_avatar_session)
            page.update()
            broadcast_sync()

        def on_av_error(msg: str):
            avatar_status.value = msg
            avatar_status.color = ACCENT
            page.update()

        avatar_upload_cb["on_progress"] = on_av_progress
        avatar_upload_cb["on_done"] = on_av_done
        avatar_upload_cb["on_error"] = on_av_error

        if hasattr(ft, "PickFiles"):
            change_photo_btn = ft.Button(
                content="Upload Profile Photo",
                icon=ft.Icons.CAMERA_ALT_OUTLINED,
                bgcolor=SURFACE,
                color=TEXT,
                icon_color=ACCENT,
                height=38,
                action=ft.PickFiles(
                    avatar_picker,
                    allow_multiple=False,
                    file_type=ft.FilePickerFileType.IMAGE,
                    with_data=True,
                    compression_quality=80,
                    cancel_upload_on_window_blur=False,
                ),
            )
        else:
            change_photo_btn = ft.Button(
                content="Upload Profile Photo",
                icon=ft.Icons.CAMERA_ALT_OUTLINED,
                bgcolor=SURFACE,
                color=TEXT,
                icon_color=ACCENT,
                height=38,
                on_click=fallback_pick_avatar_photo,
            )

        # Stats row
        stats = ft.Row(
            [
                ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(12, 10, 12, 10),
                    expand=True,
                    content=ft.Column(
                        [
                            ft.Text(
                                str(val),
                                size=16,
                                weight=ft.FontWeight.W_700,
                                color=TEXT,
                            ),
                            ft.Text(lbl, size=12, color=MUTED),
                        ],
                        spacing=2,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                )
                for lbl, val in [
                    ("Posts", len(mine)),
                    ("Likes", sum(p.get("likes", 0) for p in mine)),
                    ("Comments", sum(p.get("comments", 0) for p in mine)),
                ]
            ],
            spacing=8,
        )

        # Profile fields
        uname = field("Display Name", value=profile["username"])
        loc = field("Location", value=profile["location"])
        bio = field(
            "Bio", value=profile["bio"], multiline=True, min_lines=2, max_lines=3
        )
        profile_err = ft.Text("", size=12, color=ACCENT, visible=False)

        # Gmail Connection section
        gmail_input = field("Gmail Address", "yourname@gmail.com", value=profile["email"])
        gmail_pw = field(
            "Account Password",
            "Create or enter password (min 6 chars)",
            password=True,
            can_reveal_password=True,
        )
        gmail_msg = ft.Text("", size=12, color=MUTED, visible=False)

        async def start_google_oauth(e):
            if not GoogleOAuthProvider or not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
                gmail_msg.value = (
                    "Use direct Gmail connect below (or set GOOGLE_CLIENT_ID & "
                    "GOOGLE_CLIENT_SECRET on Render for 1-click Google OAuth)."
                )
                gmail_msg.color = MUTED
                gmail_msg.visible = True
                page.update()
                return
            provider = GoogleOAuthProvider(
                client_id=GOOGLE_CLIENT_ID,
                client_secret=GOOGLE_CLIENT_SECRET,
                redirect_url=f"{PUBLIC_APP_URL}/oauth_callback",
            )
            page.pop_dialog()
            await page.login(provider)

        async def connect_gmail_direct(e):
            raw_email = (gmail_input.value or "").strip().lower()
            raw_pw = gmail_pw.value or ""
            if not _is_valid_gmail(raw_email):
                gmail_msg.value = "Please enter a valid @gmail.com address."
                gmail_msg.color = ACCENT
                gmail_msg.visible = True
                gmail_msg.update()
                return
            if len(raw_pw) < 6:
                gmail_msg.value = "Password must be at least 6 characters."
                gmail_msg.color = ACCENT
                gmail_msg.visible = True
                gmail_msg.update()
                return

            existing = ACCOUNTS.get(raw_email)
            if existing and existing.get("pw_hash"):
                _, check_hash = _hash_password(raw_pw, existing.get("salt"))
                if not hmac.compare_digest(check_hash, existing["pw_hash"]):
                    gmail_msg.value = "Incorrect password for this Gmail account."
                    gmail_msg.color = ACCENT
                    gmail_msg.visible = True
                    gmail_msg.update()
                    return
                apply_account_to_session(raw_email)
            else:
                # Register & connect new Gmail account
                salt, pw_hash = _hash_password(raw_pw)
                chosen_name = (uname.value or "").strip()
                if not chosen_name or chosen_name.lower() == "you":
                    chosen_name = raw_email.split("@")[0]
                auto_avatar = profile["avatar_src"] or fetch_gravatar_avatar(raw_email)
                ACCOUNTS[raw_email] = {
                    "email": raw_email,
                    "username": chosen_name,
                    "location": (loc.value or "").strip() or "Davao City",
                    "bio": (bio.value or "").strip() or "Component hunter & builder",
                    "avatar_src": auto_avatar,
                    "salt": salt,
                    "pw_hash": pw_hash,
                }
                # Best-effort sync with Supabase Auth if enabled
                if supabase:
                    try:
                        supabase.auth.sign_up({"email": raw_email, "password": raw_pw})
                    except Exception:
                        pass
                save_accounts_async()
                apply_account_to_session(raw_email)

            await persist_client_session()
            refresh_header_identity()
            render_feed()
            page.pop_dialog()
            page.update()
            broadcast_sync()

        async def disconnect_gmail(e):
            profile["email"] = ""
            await persist_client_session()
            refresh_header_identity()
            render_feed()
            page.pop_dialog()
            page.update()

        async def save_profile(e):
            name = (uname.value or "").strip()
            if not name:
                profile_err.value, profile_err.visible = (
                    "Display name cannot be empty.",
                    True,
                )
                profile_err.update()
                return
            profile["username"] = name
            profile["location"] = (loc.value or "").strip()
            profile["bio"] = (bio.value or "").strip()
            sync_profile_to_account()
            await persist_client_session()
            refresh_header_identity()
            render_feed()
            page.pop_dialog()
            page.update()
            broadcast_sync()

        if profile["email"]:
            gmail_section = ft.Container(
                bgcolor=SURFACE,
                border_radius=14,
                padding=pad(14, 12, 14, 12),
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Icon(
                                    ft.Icons.VERIFIED_ROUNDED,
                                    color=GMAIL_BLUE,
                                    size=20,
                                ),
                                ft.Column(
                                    [
                                        ft.Text(
                                            "Gmail Account Connected",
                                            size=13,
                                            weight=ft.FontWeight.W_700,
                                            color=TEXT,
                                        ),
                                        ft.Text(
                                            profile["email"], size=12, color=MUTED
                                        ),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                                ft.TextButton(
                                    "Sign Out",
                                    on_click=disconnect_gmail,
                                ),
                            ],
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        )
                    ],
                    spacing=6,
                ),
            )
        else:
            gmail_controls: list[ft.Control] = [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.MAIL_OUTLINE, color=GMAIL_BLUE, size=20),
                        ft.Text(
                            "Connect Gmail Account",
                            size=14,
                            weight=ft.FontWeight.W_700,
                            color=TEXT,
                        ),
                    ],
                    spacing=8,
                ),
                gmail_input,
                gmail_pw,
                gmail_msg,
                pill_btn(
                    "Sign In / Connect Gmail",
                    connect_gmail_direct,
                    bgcolor=GMAIL_BLUE,
                    text_color=TEXT,
                    icon=ft.Icons.LOGIN_ROUNDED,
                ),
            ]
            if GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET:
                gmail_controls.insert(
                    1,
                    pill_btn(
                        "Continue with Google OAuth",
                        start_google_oauth,
                        bgcolor=TEXT,
                        text_color=ON_ACCENT,
                        icon=ft.Icons.ACCOUNT_CIRCLE_OUTLINED,
                    ),
                )
            gmail_section = ft.Container(
                bgcolor=NAV_BORDER,
                border_radius=14,
                padding=pad(12, 12, 12, 12),
                content=ft.Column(gmail_controls, spacing=8),
            )

        header = ft.Row(
            [
                sheet_avatar_holder,
                ft.Column(
                    [
                        ft.Text(
                            profile["username"],
                            size=16,
                            weight=ft.FontWeight.W_700,
                            color=TEXT,
                        ),
                        ft.Text(
                            profile["email"]
                            or (profile["location"] or "Guest · Not connected"),
                            size=12,
                            color=GMAIL_BLUE if profile["email"] else MUTED,
                        ),
                        change_photo_btn,
                    ],
                    spacing=4,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        show_sheet(
            header,
            [
                avatar_status,
                gmail_section,
                stats,
                uname,
                loc,
                bio,
                profile_err,
                pill_btn("Save Profile", save_profile),
            ],
        )

    refresh_header_identity()
    render_feed()

    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Column(
                [
                    build_header(
                        on_search=on_search,
                        on_profile=open_profile,
                        search_ref=search_ref,
                        avatar_holder=header_avatar_slot,
                    ),
                    gmail_bar_slot,
                    feed,
                    build_nav(
                        on_home=go_home,
                        on_search=focus_search,
                        on_create=open_create_post,
                        on_notifications=open_notifications,
                        on_profile=open_profile,
                    ),
                ],
                spacing=0,
                expand=True,
            ),
        )
    )

    # Restore saved Gmail session or guest profile after services are mounted on client
    try:
        restored = False
        saved_guest = await prefs.get("cl_guest_profile")
        if isinstance(saved_guest, str) and saved_guest:
            g_obj = json.loads(saved_guest)
            if isinstance(g_obj, dict):
                profile["username"] = g_obj.get("username") or profile["username"]
                profile["location"] = g_obj.get("location") or profile["location"]
                profile["bio"] = g_obj.get("bio") or profile["bio"]
                if g_obj.get("avatar_src"):
                    profile["avatar_src"] = resolve_media_src(g_obj["avatar_src"])
                restored = True

        saved_token = await prefs.get("cl_gmail_session")
        verified_email = _verify_session_token(
            saved_token if isinstance(saved_token, str) else None
        )
        if verified_email and verified_email in ACCOUNTS:
            apply_account_to_session(verified_email)
            restored = True

        if restored:
            refresh_header_identity()
            render_feed()
            page.update()
    except Exception:
        pass


def run_server():
    port = int(os.environ.get("PORT", 8550))
    start_keep_alive()
    ft.run(
        main,
        view=ft.AppView.WEB_BROWSER,
        host="0.0.0.0",
        port=port,
        upload_dir=TEMP_UPLOAD_FOLDER,
        assets_dir=TEMP_UPLOAD_FOLDER,
    )


if __name__ == "__main__":
    run_server()
