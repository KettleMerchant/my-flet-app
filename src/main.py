"""
Component Locator - Cloud Feed App built with Flet 1.x + Supabase Storage.

Features:
- Individual Gmail Accounts: Dedicated "Sign In" and "Create Account" tabs,
  unique per-user profiles, per-account liked posts, author mini-profiles on
  every post card, Switch Account / Sign Out, and persistent sessions.
- Smart Auto-Crop Profile Pictures (Pillow): Automatically fixes phone camera
  EXIF rotation and center-crops any portrait/landscape photo into a crisp
  256x256 1:1 square avatar.
- Fixed Flet 1.1.4 FilePicker service registration + Android APK v1.3 native
  Gallery/Photo Picker integration.
- Smooth Loading Indicators (`ft.ProgressRing`) on Gmail Sign-In, Account
  Creation, Post Publishing, Profile Saving, and Photo Uploading/Cropping.
- Same-origin media cache (`TEMP_UPLOAD_FOLDER` + Supabase Storage backup) so
  every post image, pasted external URL, and profile picture renders reliably
  under `Cross-Origin-Embedder-Policy: require-corp`.
- Render free-tier keep-alive background self-ping every 10 minutes.
"""

import asyncio
import hashlib
import hmac
import io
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
    from PIL import Image as PilImage, ImageOps as PilImageOps
except ImportError:
    PilImage = None  # type: ignore
    PilImageOps = None  # type: ignore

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
ASSETS_SRC_FOLDER = os.path.join(BASE_DIR, "assets")
os.makedirs(TEMP_UPLOAD_FOLDER, exist_ok=True)
LOCAL_POSTS_FILE = os.path.join(BASE_DIR, "posts_data.json")
LOCAL_ACCOUNTS_FILE = os.path.join(BASE_DIR, "accounts_data.json")
LOCAL_NOTIFS_FILE = os.path.join(BASE_DIR, "notifs_data.json")

# Expose bundled latest Android APK via same-origin static folder if present
BUNDLED_APK_SRC = os.path.join(ASSETS_SRC_FOLDER, "component-locator.apk")
BUNDLED_APK_DST = os.path.join(TEMP_UPLOAD_FOLDER, "component-locator.apk")
if os.path.exists(BUNDLED_APK_SRC):
    try:
        shutil.copyfile(BUNDLED_APK_SRC, BUNDLED_APK_DST)
    except OSError:
        pass

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
BUCKET_NAME = "uploads"
REMOTE_POSTS_OBJECT = "_feed_posts.json"
REMOTE_SNAPSHOT_DIR = "_feed_snapshots"
REMOTE_ACCOUNTS_OBJECT = "_user_accounts.json"
REMOTE_ACCOUNTS_SNAPSHOT_DIR = "_account_snapshots"
REMOTE_NOTIFS_OBJECT = "_feed_notifs.json"
REMOTE_NOTIFS_SNAPSHOT_DIR = "_notif_snapshots"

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
CLOUD_SYNC_STATE = {
    "connected": bool(supabase),
    "ok": bool(supabase),
    "detail": (
        "Connected to Supabase Cloud"
        if supabase
        else "Local mode (no Supabase env)"
    ),
}
_STORE_LOCK = threading.Lock()
_MEDIA_LOCK = threading.Lock()


def _attach_service(page: ft.Page, svc) -> None:
    """
    Safely attach a Flet Service across Flet 1.1.2 - 1.1.4+.
    In Flet 1.1.4+, Service._auto_register=True already registers the service in
    `page._services`; appending it to `page.services` as well would duplicate its
    control ID in two registries and break `ft.PickFiles` ClientActions!
    """
    if getattr(svc, "_auto_register", False) and hasattr(page, "_services"):
        return
    if svc not in page.services:
        page.services.append(svc)


# ---------- Auto-Crop & Image Processing (Pillow) ----------
def auto_crop_avatar_bytes(raw_bytes: bytes, size: int = 256) -> tuple[bytes, str]:
    """
    Auto-orient (EXIF) and smart center-crop any uploaded profile picture into a
    crisp 1:1 square (256x256, slightly upper-center biased so faces fit cleanly).
    """
    if not PilImage or not PilImageOps or not raw_bytes:
        return raw_bytes, "avatar.jpg"
    try:
        with PilImage.open(io.BytesIO(raw_bytes)) as im:
            im = PilImageOps.exif_transpose(im)
            if im.mode in ("RGBA", "LA") or (
                im.mode == "P" and "transparency" in im.info
            ):
                rgba = im.convert("RGBA")
                bg = PilImage.new("RGBA", rgba.size, (26, 30, 39, 255))
                bg.alpha_composite(rgba)
                im = bg.convert("RGB")
            else:
                im = im.convert("RGB")

            cropped = PilImageOps.fit(
                im,
                (size, size),
                method=PilImage.Resampling.LANCZOS,
                centering=(0.5, 0.42),
            )
            out = io.BytesIO()
            cropped.save(out, format="JPEG", quality=90, optimize=True)
            return out.getvalue(), "avatar_cropped.jpg"
    except Exception as ex:
        print(f"[media] avatar auto-crop fallback: {ex}", flush=True)
        return raw_bytes, "avatar.jpg"


def normalize_post_image_bytes(
    raw_bytes: bytes, original_name: str = "photo.jpg"
) -> tuple[bytes, str]:
    """Auto-fix EXIF phone rotation and cap huge 12MP photos to 1280px max edge."""
    if not PilImage or not PilImageOps or not raw_bytes:
        return raw_bytes, original_name
    if original_name.lower().endswith((".svg", ".gif")):
        return raw_bytes, original_name
    try:
        with PilImage.open(io.BytesIO(raw_bytes)) as im:
            im = PilImageOps.exif_transpose(im)
            if max(im.size) > 1280:
                im.thumbnail((1280, 1280), PilImage.Resampling.LANCZOS)
            if im.mode in ("RGBA", "LA", "P"):
                out = io.BytesIO()
                im.save(out, format="PNG", optimize=True)
                base = os.path.splitext(original_name)[0] or "photo"
                return out.getvalue(), f"{base}.png"
            im = im.convert("RGB")
            out = io.BytesIO()
            im.save(out, format="JPEG", quality=86, optimize=True)
            base = os.path.splitext(original_name)[0] or "photo"
            return out.getvalue(), f"{base}.jpg"
    except Exception:
        return raw_bytes, original_name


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


def _download_storage_bytes(storage_key: str) -> bytes | None:
    """
    Download an object from Supabase Storage using both the authenticated SDK
    endpoint (works for private buckets) and the public URL endpoint with
    cache-busting (works for public buckets even without SELECT RLS policies).
    """
    if not supabase or not storage_key:
        return None

    try:
        data = supabase.storage.from_(BUCKET_NAME).download(storage_key)
        if data:
            return data
    except Exception:
        pass

    try:
        pub_url = supabase.storage.from_(BUCKET_NAME).get_public_url(storage_key)
        if pub_url:
            sep = "&" if "?" in pub_url else "?"
            bust_url = f"{pub_url}{sep}t={int(time.time() * 1000)}"
            req = urllib.request.Request(
                bust_url,
                headers={
                    "User-Agent": "ComponentLocator/1.4",
                    "Cache-Control": "no-cache",
                },
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                if resp.status == 200:
                    data = resp.read()
                    if data:
                        return data
    except Exception:
        pass

    return None


def _upload_media_to_supabase_sync(
    local_path: str, storage_key: str, content_type: str
) -> bool:
    if not supabase or not os.path.exists(local_path):
        return False
    last_err = ""
    for opts in (
        {"content-type": content_type, "upsert": "true"},
        {"content-type": content_type},
        {"content-type": "image/jpeg", "upsert": "true"},
        {"content-type": "image/jpeg"},
    ):
        try:
            with open(local_path, "rb") as f:
                supabase.storage.from_(BUCKET_NAME).upload(
                    path=storage_key,
                    file=f,
                    file_options=opts,
                )
            return True
        except Exception as ex:
            last_err = str(ex)
    print(
        f"[media] supabase backup warning for {storage_key}: {last_err}",
        flush=True,
    )
    return False


def _upload_media_to_supabase_async(
    local_path: str, storage_key: str, content_type: str
):
    if not supabase or not os.path.exists(local_path):
        return
    threading.Thread(
        target=_upload_media_to_supabase_sync,
        args=(local_path, storage_key, content_type),
        daemon=True,
    ).start()


def store_image_bytes(
    raw_bytes: bytes,
    original_name: str = "photo.jpg",
    is_avatar: bool = False,
) -> tuple[str, bytes]:
    """
    Process (auto-crop if avatar, auto-orient if post), save locally for
    same-origin serving, back up reliably to Supabase Storage, and return `(url, bytes)`.
    """
    if is_avatar:
        processed_bytes, final_name = auto_crop_avatar_bytes(raw_bytes)
    else:
        processed_bytes, final_name = normalize_post_image_bytes(
            raw_bytes, original_name
        )

    content_type = mimetypes.guess_type(final_name)[0] or "image/jpeg"
    ext = _guess_ext(final_name, content_type)
    digest = hashlib.sha256(processed_bytes).hexdigest()[:12]
    prefix = "pfp" if is_avatar else "media"
    storage_key = f"{prefix}_{int(time.time())}_{digest}{ext}"
    local_path = os.path.join(TEMP_UPLOAD_FOLDER, storage_key)
    with open(local_path, "wb") as f:
        f.write(processed_bytes)
    _upload_media_to_supabase_sync(local_path, storage_key, content_type)
    return f"/{storage_key}", processed_bytes


def cache_external_image(url: str, is_avatar: bool = False) -> str | None:
    """Download an external image URL to TEMP_UPLOAD_FOLDER so COEP never blocks it."""
    url = (url or "").strip()
    if not url:
        return None

    supa_marker = f"/storage/v1/object/public/{BUCKET_NAME}/"
    if supa_marker in url:
        raw_key = urllib.parse.unquote(url.split(supa_marker, 1)[1].split("?", 1)[0])
        safe_key = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(raw_key))
        local_target = os.path.join(TEMP_UPLOAD_FOLDER, safe_key)
        if os.path.exists(local_target) and os.path.getsize(local_target) > 0:
            return f"/{safe_key}"
        if supabase:
            data = _download_storage_bytes(raw_key)
            if data:
                try:
                    with open(local_target, "wb") as f:
                        f.write(data)
                    return f"/{safe_key}"
                except OSError:
                    pass

    prefix = "extpfp" if is_avatar else "ext"
    url_hash = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    with _MEDIA_LOCK:
        for existing in os.listdir(TEMP_UPLOAD_FOLDER):
            if existing.startswith(f"{prefix}_{url_hash}."):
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
        with urllib.request.urlopen(req, timeout=10) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "text/html" in ctype.lower():
                return None
            data = resp.read(10 * 1024 * 1024)
            if not data:
                return None
            if is_avatar:
                data, _ = auto_crop_avatar_bytes(data)
                ctype = "image/jpeg"
                ext = ".jpg"
            else:
                ext = _guess_ext(url, ctype)
            filename = f"{prefix}_{url_hash}{ext}"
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


def resolve_media_src(src: str | None, is_avatar: bool = False) -> str | None:
    if not src or not isinstance(src, str):
        return None
    s = src.strip()
    if not s:
        return None

    if s.startswith("http://") or s.startswith("https://"):
        return cache_external_image(s, is_avatar=is_avatar)

    key = os.path.basename(s.lstrip("/"))
    if not key:
        return None
    local_path = os.path.join(TEMP_UPLOAD_FOLDER, key)
    if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        return f"/{key}"

    if supabase:
        data = _download_storage_bytes(key)
        if data:
            try:
                with open(local_path, "wb") as f:
                    f.write(data)
                return f"/{key}"
            except OSError as ex:
                print(f"[media] cache write failed for {key}: {ex}", flush=True)

    return f"/{key}" if os.path.exists(local_path) else None


def fetch_gravatar_avatar(email: str) -> str | None:
    clean = (email or "").strip().lower()
    if not clean:
        return None
    md5_hex = hashlib.md5(clean.encode("utf-8")).hexdigest()
    grav_url = f"https://www.gravatar.com/avatar/{md5_hex}?s=256&d=404"
    return cache_external_image(grav_url, is_avatar=True)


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


# ---------- Persistence (Posts, Individual Gmail Accounts & Notifications) ----------
def _pick_newer_state(current, candidate):
    if not isinstance(candidate, dict):
        return current
    if not isinstance(current, dict):
        return candidate
    if candidate.get("updated_at", 0) >= current.get("updated_at", 0):
        return candidate
    return current


def _download_json_from_supabase(primary_obj: str, snap_dir: str):
    loaded = None
    if not supabase:
        return None

    jpeg_alias = os.path.splitext(primary_obj)[0] + ".jpg"
    for obj_key in (primary_obj, jpeg_alias):
        try:
            data = _download_storage_bytes(obj_key)
            if data:
                parsed = json.loads(data.decode("utf-8"))
                loaded = _pick_newer_state(loaded, parsed)
        except Exception:
            pass

    try:
        items = supabase.storage.from_(BUCKET_NAME).list(snap_dir)
        names = sorted(
            [
                it["name"]
                for it in (items or [])
                if isinstance(it, dict)
                and it.get("name", "").endswith((".json", ".jpg"))
            ],
            reverse=True,
        )
        if names:
            snap_bytes = _download_storage_bytes(f"{snap_dir}/{names[0]}")
            if snap_bytes:
                snap_data = json.loads(snap_bytes.decode("utf-8"))
                loaded = _pick_newer_state(loaded, snap_data)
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

        jpeg_alias = os.path.splitext(primary_obj)[0] + ".jpg"
        snap_path = f"{snap_dir}/{int(time.time() * 1000)}.jpg"
        tmp_remote = os.path.join(TEMP_UPLOAD_FOLDER, f"_sync_{uuid.uuid4().hex}.json")
        last_err = ""
        synced = False
        try:
            with open(tmp_remote, "wb") as f:
                f.write(payload_bytes)

            attempts = [
                (
                    "upload",
                    primary_obj,
                    {
                        "content-type": "application/json",
                        "upsert": "true",
                        "cache-control": "0",
                    },
                ),
                (
                    "update",
                    primary_obj,
                    {"content-type": "application/json", "cache-control": "0"},
                ),
                (
                    "upload",
                    jpeg_alias,
                    {
                        "content-type": "image/jpeg",
                        "upsert": "true",
                        "cache-control": "0",
                    },
                ),
                (
                    "update",
                    jpeg_alias,
                    {"content-type": "image/jpeg", "cache-control": "0"},
                ),
                (
                    "upload",
                    snap_path,
                    {"content-type": "image/jpeg", "cache-control": "0"},
                ),
            ]
            bucket = supabase.storage.from_(BUCKET_NAME)
            for method_name, obj_path, opts in attempts:
                try:
                    with open(tmp_remote, "rb") as f:
                        if method_name == "update" and hasattr(bucket, "update"):
                            bucket.update(path=obj_path, file=f, file_options=opts)
                        else:
                            bucket.upload(path=obj_path, file=f, file_options=opts)
                    synced = True
                    break
                except Exception as ex:
                    last_err = str(ex)

            if synced:
                CLOUD_SYNC_STATE["ok"] = True
                CLOUD_SYNC_STATE["detail"] = "Synced to Supabase Cloud"
            else:
                CLOUD_SYNC_STATE["ok"] = False
                CLOUD_SYNC_STATE["detail"] = f"Cloud sync error: {last_err[:90]}"
                print(
                    f"[storage] supabase sync warning ({primary_obj}): {last_err}",
                    flush=True,
                )
        except Exception as ex:
            CLOUD_SYNC_STATE["ok"] = False
            CLOUD_SYNC_STATE["detail"] = f"Cloud sync error: {str(ex)[:90]}"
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
            resolved_av = resolve_media_src(item["author_avatar"], is_avatar=True)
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
                c["avatar"] = (
                    resolve_media_src(c["avatar"], is_avatar=True) or c["avatar"]
                )
        item["comments"] = len(item["comment_list"])
        cleaned.append(item)
    return cleaned


def load_initial_state():
    global POSTS, ACCOUNTS, NOTIFICATIONS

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
        acc_loaded.get("accounts", {}) if isinstance(acc_loaded, dict) else {}
    )
    ACCOUNTS.clear()
    if isinstance(raw_accounts, dict):
        for email_key, info in raw_accounts.items():
            if isinstance(info, dict):
                info.setdefault("user_id", uuid.uuid4().hex[:10])
                info.setdefault("liked_ids", [])
                if info.get("avatar_src"):
                    info["avatar_src"] = (
                        resolve_media_src(info["avatar_src"], is_avatar=True)
                        or info["avatar_src"]
                    )
                ACCOUNTS[email_key.lower()] = info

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

    notifs_loaded = _download_json_from_supabase(
        REMOTE_NOTIFS_OBJECT, REMOTE_NOTIFS_SNAPSHOT_DIR
    )
    if notifs_loaded is None and os.path.exists(LOCAL_NOTIFS_FILE):
        try:
            with open(LOCAL_NOTIFS_FILE, "r", encoding="utf-8") as f:
                notifs_loaded = json.load(f)
        except Exception:
            notifs_loaded = None

    if isinstance(notifs_loaded, dict) and isinstance(
        notifs_loaded.get("notifications"), list
    ):
        NOTIFICATIONS = [
            n for n in notifs_loaded["notifications"] if isinstance(n, dict)
        ][:50]
    else:
        NOTIFICATIONS = []

    print(
        f"[storage] Restored {len(ACCOUNTS)} accounts, {len(POSTS)} posts, {len(NOTIFICATIONS)} notifications",
        flush=True,
    )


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


def save_notifications_async():
    snapshot = {
        "updated_at": time.time(),
        "notifications": NOTIFICATIONS[:50],
    }
    payload_bytes = json.dumps(snapshot, ensure_ascii=False).encode("utf-8")
    threading.Thread(
        target=_upload_json_to_supabase,
        args=(
            payload_bytes,
            LOCAL_NOTIFS_FILE,
            REMOTE_NOTIFS_OBJECT,
            REMOTE_NOTIFS_SNAPSHOT_DIR,
        ),
        daemon=True,
    ).start()


load_initial_state()


def lookup_author_avatar(post_or_comment: dict) -> str | None:
    email = (post_or_comment.get("author_email") or "").strip().lower()
    if email and email in ACCOUNTS:
        av = ACCOUNTS[email].get("avatar_src")
        if av:
            return resolve_media_src(av, is_avatar=True)
    direct = post_or_comment.get("author_avatar") or post_or_comment.get("avatar")
    if direct:
        return resolve_media_src(direct, is_avatar=True)
    uname = (
        post_or_comment.get("username") or post_or_comment.get("author") or ""
    ).strip().lower()
    if uname:
        for acc in ACCOUNTS.values():
            if (acc.get("username") or "").strip().lower() == uname and acc.get(
                "avatar_src"
            ):
                return resolve_media_src(acc["avatar_src"], is_avatar=True)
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
    resolved = (
        resolve_media_src(image_src, is_avatar=True)
        if isinstance(image_src, str)
        else image_src
    )

    inner_size = max(12, size - 4)
    if resolved:
        inner = ft.Image(
            src=resolved,
            width=inner_size,
            height=inner_size,
            fit=fit_cover,
            border_radius=inner_size // 2,
            gapless_playback=True,
            error_content=ft.Icon(
                icon or ft.Icons.PERSON_OUTLINE, color=ACCENT, size=max(16, size // 2)
            ),
        )
    elif name and name.strip() and name.strip().lower() not in {"you", "guest"}:
        initial = name.strip()[0].upper()
        inner = ft.Text(
            initial,
            size=max(13, int(size * 0.42)),
            weight=ft.FontWeight.W_700,
            color=border_color,
        )
    elif icon:
        inner = ft.Icon(icon, color=border_color, size=max(18, int(size * 0.55)))
    else:
        inner = ft.Icon(
            ft.Icons.PERSON_OUTLINE, color=border_color, size=max(18, int(size * 0.52))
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


def loading_pill_btn(
    label: str,
    on_click,
    bgcolor: str = ACCENT,
    text_color: str = ON_ACCENT,
    icon=None,
    loading_label: str = "Please wait...",
):
    """
    A pill button with built-in loading spinner state (`set_loading(True/False)`).
    Prevents double-clicks and immediately displays an animated `ProgressRing`
    when signing into Gmail, creating an account, or publishing a post.
    """
    busy = {"active": False}

    def _build_idle_row():
        items: list[ft.Control] = []
        if icon:
            items.append(ft.Icon(icon, color=text_color, size=18))
        items.append(
            ft.Text(label, size=15, weight=ft.FontWeight.W_700, color=text_color)
        )
        return ft.Row(
            items,
            spacing=8,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _build_busy_row(custom_text: str | None = None):
        return ft.Row(
            [
                ft.ProgressRing(
                    width=18,
                    height=18,
                    stroke_width=2.4,
                    color=text_color,
                ),
                ft.Text(
                    custom_text or loading_label,
                    size=14,
                    weight=ft.FontWeight.W_600,
                    color=text_color,
                ),
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    async def _wrapped_click(e):
        if busy["active"]:
            return
        try:
            if asyncio.iscoroutinefunction(on_click):
                await on_click(e)
            elif on_click:
                on_click(e)
        except Exception as ex:
            print(f"[ui] button handler warning: {ex}", flush=True)
            set_loading(False)

    btn = ft.Container(
        height=44,
        border_radius=22,
        bgcolor=bgcolor,
        alignment=CENTER,
        ink=True,
        on_click=_wrapped_click,
        content=_build_idle_row(),
    )

    def set_loading(is_loading: bool, text: str | None = None):
        busy["active"] = is_loading
        btn.opacity = 0.85 if is_loading else 1.0
        btn.content = _build_busy_row(text) if is_loading else _build_idle_row()
        try:
            btn.update()
        except Exception:
            pass

    return btn, set_loading


# ---------- Header & Navigation ----------
def build_header(
    on_search=None,
    on_profile=None,
    search_ref=None,
    avatar_holder: ft.Container | None = None,
):
    search = field(
        hint="Search components or users...",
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
                nav_icon(ft.Icons.PERSON_OUTLINE, "Account", on_profile),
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
    on_author_click=None,
):
    pid = post.setdefault("id", uuid.uuid4().hex)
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

    author_tap = (lambda e: on_author_click(post)) if on_author_click else None

    header = ft.Container(
        padding=pad(16, 0, 16, 0),
        content=ft.Row(
            [
                avatar(
                    40,
                    image_src=author_pic,
                    name=post.get("username"),
                    border_color=GMAIL_BLUE if has_gmail else ACCENT,
                    on_click=author_tap,
                ),
                ft.Container(
                    expand=True,
                    ink=bool(author_tap),
                    border_radius=8,
                    on_click=author_tap,
                    content=ft.Column(
                        [
                            ft.Row(
                                name_row,
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            ft.Text(post["meta"], size=13, color=MUTED),
                        ],
                        spacing=2,
                    ),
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
        "username": "Guest",
        "location": "Davao City",
        "bio": "Component hunter & builder",
        "avatar_src": None,
    }
    liked_ids: set[str] = set()
    search_query = {"value": ""}
    search_ref = ft.Ref[ft.TextField]()

    # Persistent browser/APK session storage (safely attached across Flet 1.1.2-1.1.4+)
    prefs = ft.SharedPreferences()
    _attach_service(page, prefs)

    header_avatar_slot = ft.Container()
    account_bar_slot = ft.Container()

    def open_account_entry(e=None):
        if profile["email"]:
            open_profile_settings()
        else:
            open_auth_sheet(initial_mode="signin")

    def refresh_header_identity():
        is_connected = bool(profile["email"])
        header_avatar_slot.content = avatar(
            44,
            icon=ft.Icons.PERSON_OUTLINE,
            on_click=open_account_entry,
            image_src=profile["avatar_src"],
            name=profile["username"],
            border_color=GMAIL_BLUE if is_connected else ACCENT,
        )
        if is_connected:
            account_bar_slot.content = ft.Container(
                padding=pad(16, 0, 16, 8),
                content=ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(12, 7, 12, 7),
                    ink=True,
                    on_click=open_profile_settings,
                    content=ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.VERIFIED_ROUNDED, color=GMAIL_BLUE, size=16
                            ),
                            ft.Text(
                                f'{profile["username"]} · {profile["email"]}',
                                size=12,
                                color=TEXT_BODY,
                                expand=True,
                            ),
                            ft.Text(
                                "Account",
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
            account_bar_slot.content = ft.Container(
                padding=pad(16, 0, 16, 8),
                content=ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(12, 8, 12, 8),
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.ACCOUNT_CIRCLE_OUTLINED, color=GMAIL_BLUE, size=18),
                            ft.Text(
                                "Guest Mode",
                                size=12,
                                color=MUTED,
                                expand=True,
                            ),
                            ft.Container(
                                bgcolor=NAV_BORDER,
                                border_radius=10,
                                padding=pad(10, 5, 10, 5),
                                ink=True,
                                on_click=lambda e: open_auth_sheet("signin"),
                                content=ft.Text(
                                    "Sign In",
                                    size=12,
                                    weight=ft.FontWeight.W_600,
                                    color=TEXT,
                                ),
                            ),
                            ft.Container(
                                bgcolor=GMAIL_BLUE,
                                border_radius=10,
                                padding=pad(10, 5, 10, 5),
                                ink=True,
                                on_click=lambda e: open_auth_sheet("signup"),
                                content=ft.Text(
                                    "Create Account",
                                    size=12,
                                    weight=ft.FontWeight.W_700,
                                    color=TEXT,
                                ),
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
            ACCOUNTS[email]["liked_ids"] = list(liked_ids)
            save_accounts_async()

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
                    "cl_guest_likes", json.dumps(list(liked_ids))
                )
        except Exception:
            pass

    def apply_account_to_session(email: str):
        clean = email.strip().lower()
        acc = ACCOUNTS.get(clean, {})
        profile["email"] = clean
        profile["username"] = acc.get("username") or clean.split("@")[0]
        profile["location"] = acc.get("location") or "Davao City"
        profile["bio"] = acc.get("bio") or "Component hunter & builder"
        av = acc.get("avatar_src")
        profile["avatar_src"] = resolve_media_src(av, is_avatar=True) if av else None
        liked_ids.clear()
        for pid in acc.get("liked_ids", []):
            if isinstance(pid, str):
                liked_ids.add(pid)

    def reset_to_guest_session():
        profile["email"] = ""
        profile["username"] = "Guest"
        profile["location"] = "Davao City"
        profile["bio"] = "Component hunter & builder"
        profile["avatar_src"] = None
        liked_ids.clear()

    # ---------- Dedicated File Pickers (1. Post Image, 2. Auto-Cropped Profile Avatar) ----------
    post_upload_cb = {"on_progress": None, "on_done": None, "on_error": None}
    avatar_upload_cb = {"on_progress": None, "on_done": None, "on_error": None}

    async def _process_raw_photo_async(
        raw_bytes: bytes, filename: str, is_avatar: bool, binding: dict
    ):
        cb = binding.get("on_progress")
        if cb:
            cb(
                "Auto-cropping square profile photo..."
                if is_avatar
                else "Optimizing & saving photo..."
            )
        try:
            same_origin_url, processed_bytes = await asyncio.to_thread(
                store_image_bytes, raw_bytes, filename, is_avatar
            )
            done_cb = binding.get("on_done")
            if done_cb:
                done_cb(
                    same_origin_url,
                    processed_bytes,
                    "Profile photo auto-cropped (1:1)!"
                    if is_avatar
                    else f"Photo ready: {filename}",
                )
        except Exception as ex:
            err_cb = binding.get("on_error")
            if err_cb:
                err_cb(f"Image processing failed: {ex}")

    def _finish_upload_from_disk(filename: str, is_avatar: bool, binding: dict):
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
            page.run_task(
                _process_raw_photo_async, raw_bytes, filename, is_avatar, binding
            )
        except Exception as ex:
            err_cb = binding.get("on_error")
            if err_cb:
                err_cb(f"File read error: {ex}")

    def _make_upload_progress_handler(is_avatar: bool, binding: dict):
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
                _finish_upload_from_disk(e.file_name, is_avatar, binding)

        return _handler

    async def _handle_picked_files(
        files: list[ft.FilePickerFile],
        picker: ft.FilePicker,
        is_avatar: bool,
        binding: dict,
    ):
        if not files:
            cb = binding.get("on_progress")
            if cb:
                cb("No photo selected.")
            return
        selected = files[0]
        if selected.bytes:
            await _process_raw_photo_async(
                selected.bytes, selected.name, is_avatar, binding
            )
            return

        cb = binding.get("on_progress")
        if cb:
            cb(f"Uploading {selected.name}...")
        try:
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
        except Exception as ex:
            err_cb = binding.get("on_error")
            if err_cb:
                err_cb(f"Upload failed: {ex}")

    async def on_post_files_picked(e: ft.FilePickerResultEvent):
        await _handle_picked_files(
            e.files, post_picker, is_avatar=False, binding=post_upload_cb
        )

    async def on_avatar_files_picked(e: ft.FilePickerResultEvent):
        await _handle_picked_files(
            e.files, avatar_picker, is_avatar=True, binding=avatar_upload_cb
        )

    post_picker = ft.FilePicker(
        on_result=on_post_files_picked,
        on_upload=_make_upload_progress_handler(False, post_upload_cb),
    )
    avatar_picker = ft.FilePicker(
        on_result=on_avatar_files_picked,
        on_upload=_make_upload_progress_handler(True, avatar_upload_cb),
    )
    _attach_service(page, post_picker)
    _attach_service(page, avatar_picker)

    async def fallback_pick_post_photo(e):
        try:
            files = await post_picker.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.IMAGE,
                with_data=False,
                cancel_upload_on_window_blur=False,
            )
            await _handle_picked_files(files, post_picker, False, post_upload_cb)
        except Exception as ex:
            err_cb = post_upload_cb.get("on_error")
            if err_cb:
                err_cb(f"Photo picker unavailable: {ex}")

    async def fallback_pick_avatar_photo(e):
        try:
            files = await avatar_picker.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.IMAGE,
                with_data=False,
                cancel_upload_on_window_blur=False,
            )
            await _handle_picked_files(files, avatar_picker, True, avatar_upload_cb)
        except Exception as ex:
            err_cb = avatar_upload_cb.get("on_error")
            if err_cb:
                err_cb(f"Photo picker unavailable: {ex}")

    def make_photo_picker_button(label: str, icon, for_avatar: bool, height: int = 42):
        target_picker = avatar_picker if for_avatar else post_picker
        fallback_fn = fallback_pick_avatar_photo if for_avatar else fallback_pick_post_photo
        if hasattr(ft, "PickFiles"):
            return ft.Button(
                content=label,
                icon=icon,
                bgcolor=SURFACE,
                color=TEXT,
                icon_color=ACCENT,
                height=height,
                action=ft.PickFiles(
                    target_picker,
                    allow_multiple=False,
                    file_type=ft.FilePickerFileType.IMAGE,
                    with_data=False,
                    cancel_upload_on_window_blur=False,
                ),
            )
        return ft.Button(
            content=label,
            icon=icon,
            bgcolor=SURFACE,
            color=TEXT,
            icon_color=ACCENT,
            height=height,
            on_click=fallback_fn,
        )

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
        cached_pic = (
            await asyncio.to_thread(cache_external_image, g_pic_raw, True)
            if g_pic_raw
            else None
        )

        existing = ACCOUNTS.get(email, {})
        ACCOUNTS[email] = {
            "user_id": existing.get("user_id") or uuid.uuid4().hex[:10],
            "email": email,
            "username": existing.get("username") or g_name,
            "location": existing.get("location") or "Davao City",
            "bio": existing.get("bio") or "Component hunter & builder",
            "avatar_src": existing.get("avatar_src") or cached_pic,
            "liked_ids": existing.get("liked_ids", []),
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
        save_notifications_async()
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
        if profile["email"] and profile["email"] in ACCOUNTS:
            ACCOUNTS[profile["email"]]["liked_ids"] = list(liked_ids)
            save_accounts_async()
        else:
            page.run_task(persist_client_session)

        if liked_now:
            author_email = (post.get("author_email") or "").strip().lower()
            actor_email = (profile["email"] or "").strip().lower()
            is_self = bool(actor_email and author_email and actor_email == author_email)
            if not is_self:
                NOTIFICATIONS.insert(
                    0,
                    {
                        "category": "personal",
                        "kind": "like",
                        "target_email": author_email,
                        "target_username": post.get("username", ""),
                        "actor_email": actor_email,
                        "text": f'{profile["username"]} liked your post "{post["description"][:36]}"',
                        "meta": "Just now",
                    },
                )
        broadcast_sync()

    # ---------- View Any User's Individual Public Profile ----------
    def open_user_public_profile(post):
        author_email = (post.get("author_email") or "").strip().lower()
        if author_email and author_email == (profile["email"] or "").lower():
            open_profile_settings()
            return

        acc = ACCOUNTS.get(author_email, {}) if author_email else {}
        uname = acc.get("username") or post.get("username") or "User"
        uloc = acc.get("location") or extract_location(post)
        ubio = acc.get("bio") or "Component Locator member"
        uav = lookup_author_avatar(post)

        user_posts = [
            p
            for p in POSTS
            if (author_email and (p.get("author_email") or "").lower() == author_email)
            or (not author_email and p.get("username") == uname)
        ]

        def filter_by_author(e):
            search_query["value"] = uname
            if search_ref.current:
                search_ref.current.value = uname
                search_ref.current.update()
            render_feed()
            feed.update()
            page.pop_dialog()

        header = ft.Row(
            [
                avatar(
                    56,
                    image_src=uav,
                    name=uname,
                    border_color=GMAIL_BLUE if author_email else ACCENT,
                ),
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(
                                    uname,
                                    size=16,
                                    weight=ft.FontWeight.W_700,
                                    color=TEXT,
                                ),
                                *(
                                    [
                                        ft.Icon(
                                            ft.Icons.VERIFIED_ROUNDED,
                                            color=GMAIL_BLUE,
                                            size=16,
                                        )
                                    ]
                                    if author_email
                                    else []
                                ),
                            ],
                            spacing=6,
                        ),
                        ft.Text(uloc, size=12, color=MUTED),
                    ],
                    spacing=2,
                    expand=True,
                ),
            ],
            spacing=12,
        )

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
                    ("Posts", len(user_posts)),
                    ("Likes", sum(p.get("likes", 0) for p in user_posts)),
                    ("Comments", sum(p.get("comments", 0) for p in user_posts)),
                ]
            ],
            spacing=8,
        )
        filter_btn, _ = loading_pill_btn(
            f"View {uname}'s Posts ({len(user_posts)})",
            filter_by_author,
            icon=ft.Icons.GRID_VIEW_ROUNDED,
        )
        show_sheet(
            header,
            [
                ft.Container(
                    bgcolor=SURFACE,
                    border_radius=12,
                    padding=pad(12, 10, 12, 10),
                    content=ft.Text(ubio, size=13, color=TEXT_BODY),
                ),
                stats,
                filter_btn,
            ],
            spacing=12,
        )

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
            author_email = (post.get("author_email") or "").strip().lower()
            actor_email = (profile["email"] or "").strip().lower()
            is_self = bool(actor_email and author_email and actor_email == author_email)
            if not is_self:
                NOTIFICATIONS.insert(
                    0,
                    {
                        "category": "personal",
                        "kind": "comment",
                        "target_email": author_email,
                        "target_username": post.get("username", ""),
                        "actor_email": actor_email,
                        "text": f'{profile["username"]} commented on your post: "{text[:40]}"',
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
                on_click=lambda e: (page.pop_dialog(), open_user_public_profile(post)),
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.PERSON_OUTLINE, color=TEXT, size=22),
                        ft.Text(f'View {post["username"]}\'s Profile', size=14, color=TEXT),
                    ],
                    spacing=12,
                ),
            ),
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
            ),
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
                                f"Owned by {post['username']} (sign into their account to delete)",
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
            on_author_click=open_user_public_profile,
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
                                "Create an account and tap + below to share a component photo, price, and location.",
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

    def focus_search(e):
        def apply_query(q_val: str, close_sheet: bool = False):
            search_query["value"] = q_val
            if search_ref.current:
                search_ref.current.value = q_val
                try:
                    search_ref.current.update()
                except Exception:
                    pass
            render_feed()
            feed.update()
            count = sum(1 for p in POSTS if matches(p, q_val))
            count_text.value = (
                f"{count} matching post{'s' if count != 1 else ''}"
                if q_val.strip()
                else f"Showing all {len(POSTS)} post{'s' if len(POSTS) != 1 else ''}"
            )
            if close_sheet:
                page.pop_dialog()
            else:
                try:
                    count_text.update()
                except Exception:
                    pass

        initial_q = search_query["value"]
        initial_count = sum(1 for p in POSTS if matches(p, initial_q))
        count_text = ft.Text(
            (
                f"{initial_count} matching post{'s' if initial_count != 1 else ''}"
                if initial_q.strip()
                else f"Showing all {len(POSTS)} post{'s' if len(POSTS) != 1 else ''}"
            ),
            size=12,
            color=MUTED,
        )

        sheet_input = field(
            hint="Search components, tags, location, or users...",
            value=initial_q,
            prefix_icon=ft.Icons.SEARCH,
            autofocus=True,
            border_radius=20,
            content_padding=pad(12, 10, 14, 10),
            on_change=lambda ev: apply_query(ev.control.value or "", False),
            on_submit=lambda ev: apply_query(ev.control.value or "", True),
        )

        seen_tags: list[str] = []
        seen_lower: set[str] = set()
        for p in POSTS:
            for t in p.get("labels", []):
                clean_t = (t or "").strip()
                if clean_t and clean_t.lower() not in seen_lower:
                    seen_lower.add(clean_t.lower())
                    seen_tags.append(clean_t)
                if len(seen_tags) >= 10:
                    break
            if len(seen_tags) >= 10:
                break

        tag_controls: list[ft.Control] = []
        if seen_tags:
            tag_controls.append(
                ft.Text("Quick Tags", size=12, weight=ft.FontWeight.W_600, color=MUTED)
            )
            tag_controls.append(
                ft.Row(
                    [
                        ft.Container(
                            bgcolor=SURFACE,
                            border_radius=8,
                            padding=pad(10, 6, 10, 6),
                            ink=True,
                            on_click=lambda ev, tag=t: apply_query(tag, True),
                            content=ft.Text(
                                t,
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=ACCENT,
                            ),
                        )
                        for t in seen_tags
                    ],
                    spacing=8,
                    wrap=True,
                )
            )

        clear_btn, _ = loading_pill_btn(
            "Clear",
            lambda ev: apply_query("", True),
            bgcolor=SURFACE,
            text_color=TEXT,
            icon=ft.Icons.CLEAR_ROUNDED,
        )
        results_btn, _ = loading_pill_btn(
            "Show Results",
            lambda ev: apply_query(sheet_input.value or "", True),
            bgcolor=ACCENT,
            text_color=ON_ACCENT,
            icon=ft.Icons.SEARCH_ROUNDED,
        )

        show_sheet(
            "Search Components",
            [
                sheet_input,
                count_text,
                *tag_controls,
                ft.Row(
                    [
                        ft.Container(clear_btn, expand=True),
                        ft.Container(results_btn, expand=True),
                    ],
                    spacing=10,
                ),
            ],
            spacing=12,
        )

    def open_notifications(e):
        my_email = (profile["email"] or "").strip().lower()
        my_name = (profile["username"] or "").strip().lower()

        def _classify(n: dict) -> tuple[str, str]:
            cat = n.get("category")
            kind = n.get("kind")
            txt = (n.get("text") or "").lower()
            if not cat:
                if not n.get("target_email") and ("posted" in txt or "uploaded" in txt):
                    cat = "global"
                else:
                    cat = "personal"
            if not kind:
                if cat == "global":
                    kind = "upload"
                elif "commented" in txt:
                    kind = "comment"
                else:
                    kind = "like"
            return cat, kind

        personal_notifs: list[tuple[dict, str]] = []
        global_notifs: list[tuple[dict, str]] = []

        for n in NOTIFICATIONS:
            cat, kind = _classify(n)
            if cat == "global":
                global_notifs.append((n, kind))
            else:
                t_email = (n.get("target_email") or "").strip().lower()
                t_name = (n.get("target_username") or "").strip().lower()
                if my_email:
                    if t_email == my_email:
                        personal_notifs.append((n, kind))
                elif not t_email and t_name and t_name == my_name:
                    personal_notifs.append((n, kind))

        default_tab = (
            "personal"
            if (my_email and personal_notifs) or not global_notifs
            else "global"
        )
        tab_state = {"tab": default_tab}

        tab_personal_btn = ft.Container(
            expand=True, height=38, border_radius=10, alignment=CENTER, ink=True
        )
        tab_global_btn = ft.Container(
            expand=True, height=38, border_radius=10, alignment=CENTER, ink=True
        )
        list_view = ft.ListView(height=280, spacing=8)

        def _render_cards(entries: list[tuple[dict, str]], empty_msg: str):
            if not entries:
                return [
                    ft.Container(
                        padding=pad(12, 36, 12, 36),
                        alignment=CENTER,
                        content=ft.Text(
                            empty_msg,
                            size=13,
                            color=MUTED,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    )
                ]
            cards: list[ft.Control] = []
            for n, kind in entries[:25]:
                if kind == "like":
                    icon_name, icon_color = ft.Icons.FAVORITE_ROUNDED, ACCENT
                elif kind == "comment":
                    icon_name, icon_color = ft.Icons.CHAT_BUBBLE_ROUNDED, GMAIL_BLUE
                else:
                    icon_name, icon_color = ft.Icons.CLOUD_UPLOAD_OUTLINED, BADGE_BG
                cards.append(
                    ft.Container(
                        bgcolor=SURFACE,
                        border_radius=12,
                        padding=pad(12, 10, 12, 10),
                        content=ft.Row(
                            [
                                ft.Icon(icon_name, color=icon_color, size=20),
                                ft.Column(
                                    [
                                        ft.Text(n.get("text", ""), size=13, color=TEXT_BODY),
                                        ft.Text(n.get("meta", ""), size=11, color=MUTED),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                            ],
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                    )
                )
            return cards

        def refresh_notif_tabs():
            is_personal = tab_state["tab"] == "personal"
            tab_personal_btn.bgcolor = ACCENT if is_personal else SURFACE
            tab_personal_btn.content = ft.Text(
                f"For You ({len(personal_notifs)})",
                size=13,
                weight=ft.FontWeight.W_700 if is_personal else ft.FontWeight.W_500,
                color=ON_ACCENT if is_personal else MUTED,
            )
            tab_global_btn.bgcolor = GMAIL_BLUE if not is_personal else SURFACE
            tab_global_btn.content = ft.Text(
                f"Global Uploads ({len(global_notifs)})",
                size=13,
                weight=ft.FontWeight.W_700 if not is_personal else ft.FontWeight.W_500,
                color=TEXT if not is_personal else MUTED,
            )
            if is_personal:
                empty_msg = (
                    "No likes or comments on your posts yet."
                    if my_email
                    else "Sign in to your Gmail account to receive personal like & comment notifications."
                )
                list_view.controls = _render_cards(personal_notifs, empty_msg)
            else:
                list_view.controls = _render_cards(
                    global_notifs, "No global component uploads yet."
                )

        def switch_notif_tab(new_tab: str):
            tab_state["tab"] = new_tab
            refresh_notif_tabs()
            page.update()

        tab_personal_btn.on_click = lambda ev: switch_notif_tab("personal")
        tab_global_btn.on_click = lambda ev: switch_notif_tab("global")
        refresh_notif_tabs()

        tabs_bar = ft.Container(
            bgcolor=SURFACE,
            border_radius=12,
            padding=pad(4, 4, 4, 4),
            content=ft.Row([tab_personal_btn, tab_global_btn], spacing=6),
        )
        show_sheet("Notifications", [tabs_bar, list_view], spacing=12)

    # ---------- Create Post Sheet (with photo upload spinner & Post spinner) ----------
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

        upload_spinner = ft.ProgressRing(
            width=16, height=16, stroke_width=2.2, color=ACCENT, visible=False
        )
        upload_note = ft.Text(
            "Select a photo from your device or paste an image link",
            size=12,
            color=MUTED,
            expand=True,
        )
        upload_status_row = ft.Row(
            [upload_spinner, upload_note],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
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
            is_busy = (
                msg.startswith("Uploading")
                or msg.startswith("Optimizing")
                or msg.startswith("Auto-cropping")
            )
            draft_media["busy"] = is_busy
            upload_spinner.visible = is_busy
            upload_note.value = msg
            upload_note.color = MUTED
            page.update()

        def set_done(same_origin_src: str, raw_bytes: bytes | None, msg: str):
            draft_media["busy"] = False
            draft_media["src"] = same_origin_src
            upload_spinner.visible = False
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
            upload_spinner.visible = False
            upload_note.value = msg
            upload_note.color = ACCENT
            page.update()

        post_upload_cb["on_progress"] = set_progress
        post_upload_cb["on_done"] = set_done
        post_upload_cb["on_error"] = set_error

        pick_btn = make_photo_picker_button(
            "Upload Photo from Device",
            ft.Icons.ADD_A_PHOTO_OUTLINED,
            for_avatar=False,
            height=44,
        )

        async def submit(e):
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

            err.visible = False
            set_post_loading(True, "Publishing post...")
            page.update()

            final_image_src = draft_media["src"]
            typed_url = (img_url_field.value or "").strip()
            if not final_image_src and typed_url:
                resolved_typed = await asyncio.to_thread(resolve_media_src, typed_url)
                if not resolved_typed:
                    set_post_loading(False)
                    err.value = (
                        "Could not load that image URL. Try uploading the photo directly."
                    )
                    err.visible = True
                    page.update()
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
                    "category": "global",
                    "kind": "upload",
                    "target_email": "",
                    "actor_email": profile["email"],
                    "text": f'{profile["username"]} uploaded "{text[:36]}" ({formatted_price})',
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

        post_btn, set_post_loading = loading_pill_btn(
            "Post",
            submit,
            loading_label="Publishing post...",
        )

        posting_as = ft.Row(
            [
                avatar(
                    26,
                    image_src=profile["avatar_src"],
                    name=profile["username"],
                    border_color=GMAIL_BLUE if profile["email"] else ACCENT,
                ),
                ft.Text(
                    f'Posting as {profile["username"]}'
                    + (f' ({profile["email"]})' if profile["email"] else " (Guest)"),
                    size=12,
                    color=MUTED,
                    expand=True,
                ),
            ],
            spacing=8,
        )

        ua = (getattr(page, "client_user_agent", "") or "")
        is_old_apk = ("; wv)" in ua or "Version/4.0 Chrome/" in ua) and (
            "ComponentLocatorAPK/1.4" not in ua
        )
        old_apk_warning: list[ft.Control] = []
        if is_old_apk and os.path.exists(BUNDLED_APK_DST):
            old_apk_warning.append(
                ft.Container(
                    bgcolor="#2B161B",
                    border=border_all(1, ACCENT),
                    border_radius=12,
                    padding=pad(12, 10, 12, 10),
                    content=ft.Column(
                        [
                            ft.Text(
                                "Older APK detected — install v1.4 to enable Gallery Photo Upload:",
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=TEXT,
                            ),
                            ft.Button(
                                content="Tap to Update Android App (v1.4 · 65 KB)",
                                icon=ft.Icons.SYSTEM_UPDATE_ALT_ROUNDED,
                                bgcolor=ACCENT,
                                color=ON_ACCENT,
                                icon_color=ON_ACCENT,
                                height=36,
                                url=f"{PUBLIC_APP_URL}/component-locator.apk",
                            ),
                        ],
                        spacing=8,
                    ),
                )
            )

        show_sheet(
            "Create Post",
            [
                posting_as,
                *old_apk_warning,
                desc,
                ft.Row(
                    [ft.Container(price, expand=True), ft.Container(loc, expand=True)],
                    spacing=10,
                ),
                labels,
                ft.Row([ft.Container(pick_btn, expand=True)]),
                upload_status_row,
                preview_box,
                img_url_field,
                err,
                post_btn,
            ],
        )

    # ---------- Dedicated Individual Account Sign-In / Create-Account Sheet ----------
    def open_auth_sheet(initial_mode: str = "signin"):
        mode_state = {"mode": initial_mode}
        signup_avatar = {"src": None, "bytes": None, "busy": False}

        tab_signin_btn = ft.Container(expand=True, height=38, border_radius=10, alignment=CENTER, ink=True)
        tab_signup_btn = ft.Container(expand=True, height=38, border_radius=10, alignment=CENTER, ink=True)

        # Sign-In fields
        si_email = field("Gmail Address", "yourname@gmail.com")
        si_pw = field(
            "Password",
            "Enter your account password",
            password=True,
            can_reveal_password=True,
        )
        si_err = ft.Text("", size=12, color=ACCENT, visible=False)

        # Create-Account fields + Auto-Cropped Profile Picture Picker
        su_avatar_preview = ft.Container(
            content=avatar(64, icon=ft.Icons.ADD_A_PHOTO_OUTLINED, border_color=GMAIL_BLUE)
        )
        su_av_spinner = ft.ProgressRing(
            width=15, height=15, stroke_width=2.2, color=GMAIL_BLUE, visible=False
        )
        su_av_note = ft.Text(
            "Optional: auto-crops to 1:1 square", size=12, color=MUTED
        )
        su_pick_btn = make_photo_picker_button(
            "Choose Profile Photo",
            ft.Icons.CAMERA_ALT_OUTLINED,
            for_avatar=True,
            height=36,
        )

        def su_av_progress(msg: str):
            busy_now = (
                msg.startswith("Uploading")
                or msg.startswith("Auto-cropping")
                or msg.startswith("Optimizing")
            )
            signup_avatar["busy"] = busy_now
            su_av_spinner.visible = busy_now
            su_av_note.value = msg
            su_av_note.color = MUTED
            page.update()

        def su_av_done(same_origin_src: str, raw_bytes: bytes | None, msg: str):
            signup_avatar["busy"] = False
            signup_avatar["src"] = same_origin_src
            signup_avatar["bytes"] = raw_bytes
            su_av_spinner.visible = False
            su_avatar_preview.content = avatar(
                64,
                image_src=raw_bytes if raw_bytes else same_origin_src,
                border_color=GMAIL_BLUE,
            )
            su_av_note.value = msg
            su_av_note.color = BADGE_BG
            page.update()

        def su_av_error(msg: str):
            signup_avatar["busy"] = False
            su_av_spinner.visible = False
            su_av_note.value = msg
            su_av_note.color = ACCENT
            page.update()

        avatar_upload_cb["on_progress"] = su_av_progress
        avatar_upload_cb["on_done"] = su_av_done
        avatar_upload_cb["on_error"] = su_av_error

        su_name = field("Display Name", "e.g. Alex Electronics")
        su_email = field("Gmail Address", "yourname@gmail.com")
        su_pw = field(
            "Create Password",
            "At least 6 characters",
            password=True,
            can_reveal_password=True,
        )
        su_loc = field("City / Location", value="Davao City")
        su_err = ft.Text("", size=12, color=ACCENT, visible=False)

        async def do_signin(e):
            raw_email = (si_email.value or "").strip().lower()
            raw_pw = si_pw.value or ""
            if not _is_valid_gmail(raw_email):
                si_err.value = "Please enter a valid @gmail.com address."
                si_err.visible = True
                si_err.update()
                return
            if not raw_pw:
                si_err.value = "Please enter your password."
                si_err.visible = True
                si_err.update()
                return

            si_err.visible = False
            set_signin_loading(True, "Signing into Gmail account...")
            page.update()

            existing = ACCOUNTS.get(raw_email)
            if not existing:
                set_signin_loading(False)
                si_err.value = (
                    "No account found for that Gmail yet. Tap 'Create Account' above!"
                )
                si_err.visible = True
                page.update()
                return

            _, check_hash = await asyncio.to_thread(
                _hash_password, raw_pw, existing.get("salt")
            )
            if not hmac.compare_digest(check_hash, existing.get("pw_hash", "")):
                set_signin_loading(False)
                si_err.value = "Incorrect password. Please try again."
                si_err.visible = True
                page.update()
                return

            apply_account_to_session(raw_email)
            await persist_client_session()
            refresh_header_identity()
            render_feed()
            page.pop_dialog()
            page.update()

        async def do_signup(e):
            if signup_avatar["busy"]:
                su_err.value = "Please wait for your profile photo to finish cropping."
                su_err.visible = True
                su_err.update()
                return
            chosen_name = (su_name.value or "").strip()
            raw_email = (su_email.value or "").strip().lower()
            raw_pw = su_pw.value or ""
            chosen_loc = (su_loc.value or "").strip() or "Davao City"

            if not chosen_name:
                su_err.value = "Please enter a display name for your account."
                su_err.visible = True
                su_err.update()
                return
            if not _is_valid_gmail(raw_email):
                su_err.value = "Please enter a valid @gmail.com address."
                su_err.visible = True
                su_err.update()
                return
            if len(raw_pw) < 6:
                su_err.value = "Password must be at least 6 characters."
                su_err.visible = True
                su_err.update()
                return
            if raw_email in ACCOUNTS:
                su_err.value = (
                    "That Gmail already has an account. Switch to 'Sign In' above!"
                )
                su_err.visible = True
                su_err.update()
                return

            su_err.visible = False
            set_signup_loading(True, "Creating your Gmail account...")
            page.update()

            def _create_account_bg():
                salt, pw_hash = _hash_password(raw_pw)
                av_src = signup_avatar["src"] or fetch_gravatar_avatar(raw_email)
                if supabase:
                    try:
                        supabase.auth.sign_up({"email": raw_email, "password": raw_pw})
                    except Exception:
                        pass
                return salt, pw_hash, av_src

            salt, pw_hash, final_av = await asyncio.to_thread(_create_account_bg)
            ACCOUNTS[raw_email] = {
                "user_id": uuid.uuid4().hex[:10],
                "email": raw_email,
                "username": chosen_name,
                "location": chosen_loc,
                "bio": "Component hunter & builder",
                "avatar_src": final_av,
                "liked_ids": [],
                "salt": salt,
                "pw_hash": pw_hash,
            }
            save_accounts_async()
            apply_account_to_session(raw_email)
            await persist_client_session()
            avatar_upload_cb["on_progress"] = None
            avatar_upload_cb["on_done"] = None
            avatar_upload_cb["on_error"] = None
            refresh_header_identity()
            render_feed()
            page.pop_dialog()
            page.update()
            broadcast_sync()

        signin_btn, set_signin_loading = loading_pill_btn(
            "Sign In with Gmail",
            do_signin,
            bgcolor=GMAIL_BLUE,
            text_color=TEXT,
            icon=ft.Icons.LOGIN_ROUNDED,
            loading_label="Signing in...",
        )
        signup_btn, set_signup_loading = loading_pill_btn(
            "Create Gmail Account",
            do_signup,
            bgcolor=ACCENT,
            text_color=ON_ACCENT,
            icon=ft.Icons.PERSON_ADD_ALT_1_ROUNDED,
            loading_label="Creating account...",
        )

        si_email.on_submit = do_signin
        si_pw.on_submit = do_signin

        body_holder = ft.Column(spacing=10, tight=True)

        def refresh_tabs():
            is_si = mode_state["mode"] == "signin"
            tab_signin_btn.bgcolor = GMAIL_BLUE if is_si else SURFACE
            tab_signin_btn.content = ft.Text(
                "Sign In",
                size=13,
                weight=ft.FontWeight.W_700 if is_si else ft.FontWeight.W_500,
                color=TEXT if is_si else MUTED,
            )
            tab_signup_btn.bgcolor = ACCENT if not is_si else SURFACE
            tab_signup_btn.content = ft.Text(
                "Create Account",
                size=13,
                weight=ft.FontWeight.W_700 if not is_si else ft.FontWeight.W_500,
                color=ON_ACCENT if not is_si else MUTED,
            )
            if is_si:
                body_holder.controls = [
                    ft.Text(
                        "Sign into your individual Gmail account to sync your posts, likes, and profile picture.",
                        size=12,
                        color=MUTED,
                    ),
                    si_email,
                    si_pw,
                    si_err,
                    signin_btn,
                ]
            else:
                body_holder.controls = [
                    ft.Row(
                        [
                            su_avatar_preview,
                            ft.Column(
                                [
                                    su_pick_btn,
                                    ft.Row(
                                        [su_av_spinner, su_av_note],
                                        spacing=6,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                ],
                                spacing=4,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    su_name,
                    su_email,
                    su_pw,
                    su_loc,
                    su_err,
                    signup_btn,
                ]

        def switch_mode(new_mode: str):
            mode_state["mode"] = new_mode
            refresh_tabs()
            page.update()

        tab_signin_btn.on_click = lambda e: switch_mode("signin")
        tab_signup_btn.on_click = lambda e: switch_mode("signup")
        refresh_tabs()

        extra_oauth: list[ft.Control] = []
        if GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET and GoogleOAuthProvider:
            async def start_oauth(e):
                set_oauth_loading(True, "Opening Google Sign-In...")
                page.update()
                try:
                    provider = GoogleOAuthProvider(
                        client_id=GOOGLE_CLIENT_ID,
                        client_secret=GOOGLE_CLIENT_SECRET,
                        redirect_url=f"{PUBLIC_APP_URL}/oauth_callback",
                    )
                    page.pop_dialog()
                    await page.login(provider)
                except Exception as ex:
                    print(f"[auth] OAuth launch warning: {ex}", flush=True)
                    set_oauth_loading(False)

            oauth_btn, set_oauth_loading = loading_pill_btn(
                "Continue with Google OAuth",
                start_oauth,
                bgcolor=TEXT,
                text_color=ON_ACCENT,
                icon=ft.Icons.ACCOUNT_CIRCLE_OUTLINED,
                loading_label="Opening Google...",
            )
            extra_oauth.append(oauth_btn)

        tabs_bar = ft.Container(
            bgcolor=SURFACE,
            border_radius=12,
            padding=pad(4, 4, 4, 4),
            content=ft.Row([tab_signin_btn, tab_signup_btn], spacing=6),
        )
        apk_hint: list[ft.Control] = []
        if os.path.exists(BUNDLED_APK_DST):
            apk_hint.append(
                ft.Button(
                    content="Download Updated Android App (.apk v1.4)",
                    icon=ft.Icons.ANDROID_ROUNDED,
                    bgcolor=SURFACE,
                    color=BADGE_BG,
                    icon_color=BADGE_BG,
                    height=38,
                    url=f"{PUBLIC_APP_URL}/component-locator.apk",
                )
            )
        show_sheet(
            "Gmail Account",
            [tabs_bar, *extra_oauth, body_holder, *apk_hint],
            spacing=12,
        )

    # ---------- Signed-In Profile Settings & Auto-Cropped PFP Sheet ----------
    def open_profile_settings(e=None):
        mine = [
            p
            for p in POSTS
            if (
                profile["email"]
                and (p.get("author_email") or "").lower() == profile["email"].lower()
            )
        ]

        sheet_avatar_holder = ft.Container(
            content=avatar(
                72,
                image_src=profile["avatar_src"],
                name=profile["username"],
                border_color=GMAIL_BLUE if profile["email"] else ACCENT,
            )
        )
        av_spinner = ft.ProgressRing(
            width=15, height=15, stroke_width=2.2, color=ACCENT, visible=False
        )
        avatar_status = ft.Text(
            "Photos are automatically center-cropped to 1:1 square",
            size=12,
            color=MUTED,
            expand=True,
        )

        def on_av_progress(msg: str):
            is_busy = (
                msg.startswith("Uploading")
                or msg.startswith("Auto-cropping")
                or msg.startswith("Optimizing")
            )
            av_spinner.visible = is_busy
            avatar_status.value = msg
            avatar_status.color = MUTED
            page.update()

        async def _save_avatar_session():
            await persist_client_session()

        def on_av_done(same_origin_src: str, raw_bytes: bytes | None, msg: str):
            av_spinner.visible = False
            profile["avatar_src"] = same_origin_src
            sync_profile_to_account()
            sheet_avatar_holder.content = avatar(
                72,
                image_src=raw_bytes if raw_bytes else same_origin_src,
                name=profile["username"],
                border_color=GMAIL_BLUE if profile["email"] else ACCENT,
            )
            avatar_status.value = msg
            avatar_status.color = BADGE_BG
            refresh_header_identity()
            render_feed()
            page.run_task(_save_avatar_session)
            page.update()
            broadcast_sync()

        def on_av_error(msg: str):
            av_spinner.visible = False
            avatar_status.value = msg
            avatar_status.color = ACCENT
            page.update()

        avatar_upload_cb["on_progress"] = on_av_progress
        avatar_upload_cb["on_done"] = on_av_done
        avatar_upload_cb["on_error"] = on_av_error

        change_photo_btn = make_photo_picker_button(
            "Upload & Auto-Crop Photo",
            ft.Icons.CAMERA_ALT_OUTLINED,
            for_avatar=True,
            height=38,
        )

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

        uname = field("Display Name", value=profile["username"])
        loc = field("Location", value=profile["location"])
        bio = field(
            "Bio", value=profile["bio"], multiline=True, min_lines=2, max_lines=3
        )
        profile_err = ft.Text("", size=12, color=ACCENT, visible=False)

        async def save_profile(e):
            name = (uname.value or "").strip()
            if not name:
                profile_err.value, profile_err.visible = (
                    "Display name cannot be empty.",
                    True,
                )
                profile_err.update()
                return
            set_save_loading(True, "Saving profile...")
            page.update()

            profile["username"] = name
            profile["location"] = (loc.value or "").strip()
            profile["bio"] = (bio.value or "").strip()
            await asyncio.to_thread(sync_profile_to_account)
            await persist_client_session()
            refresh_header_identity()
            render_feed()
            page.pop_dialog()
            page.update()
            broadcast_sync()

        async def sign_out(e):
            reset_to_guest_session()
            await persist_client_session()
            refresh_header_identity()
            render_feed()
            page.pop_dialog()
            page.update()

        def switch_account(e):
            page.pop_dialog()
            open_auth_sheet("signin")

        save_btn, set_save_loading = loading_pill_btn(
            "Save Profile",
            save_profile,
            loading_label="Saving changes...",
        )

        account_badge = ft.Container(
            bgcolor=SURFACE,
            border_radius=12,
            padding=pad(12, 10, 12, 10),
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.VERIFIED_ROUNDED, color=GMAIL_BLUE, size=20),
                    ft.Column(
                        [
                            ft.Text(
                                profile["email"],
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=TEXT,
                            ),
                            ft.Text("Individual Gmail Account", size=11, color=MUTED),
                        ],
                        spacing=1,
                        expand=True,
                    ),
                    ft.TextButton("Switch", on_click=switch_account),
                    ft.TextButton("Sign Out", on_click=sign_out),
                ],
                spacing=4,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

        extra_footer: list[ft.Control] = []
        if os.path.exists(BUNDLED_APK_DST):
            extra_footer.append(
                ft.Button(
                    content="Download Updated Android App (.apk v1.4)",
                    icon=ft.Icons.ANDROID_ROUNDED,
                    bgcolor=SURFACE,
                    color=BADGE_BG,
                    icon_color=BADGE_BG,
                    height=38,
                    url=f"{PUBLIC_APP_URL}/component-locator.apk",
                )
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
                        change_photo_btn,
                    ],
                    spacing=6,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        cloud_sync_chip = ft.Container(
            bgcolor=SURFACE,
            border_radius=10,
            padding=pad(10, 7, 10, 7),
            content=ft.Row(
                [
                    ft.Icon(
                        ft.Icons.CLOUD_DONE_OUTLINED
                        if CLOUD_SYNC_STATE["ok"]
                        else ft.Icons.CLOUD_OFF_OUTLINED,
                        color=BADGE_BG if CLOUD_SYNC_STATE["ok"] else ACCENT,
                        size=16,
                    ),
                    ft.Text(
                        f'{CLOUD_SYNC_STATE["detail"]} · {len(POSTS)} posts · {len(ACCOUNTS)} accounts',
                        size=11,
                        color=MUTED,
                        expand=True,
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

        show_sheet(
            header,
            [
                ft.Row(
                    [av_spinner, avatar_status],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                cloud_sync_chip,
                account_badge,
                stats,
                uname,
                loc,
                bio,
                profile_err,
                save_btn,
                *extra_footer,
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
                        on_profile=open_account_entry,
                        search_ref=search_ref,
                        avatar_holder=header_avatar_slot,
                    ),
                    account_bar_slot,
                    feed,
                    build_nav(
                        on_home=go_home,
                        on_search=focus_search,
                        on_create=open_create_post,
                        on_notifications=open_notifications,
                        on_profile=open_account_entry,
                    ),
                ],
                spacing=0,
                expand=True,
            ),
        )
    )

    # Restore saved individual Gmail account session after services are mounted
    try:
        restored = False
        saved_token = await prefs.get("cl_gmail_session")
        verified_email = _verify_session_token(
            saved_token if isinstance(saved_token, str) else None
        )
        if verified_email and verified_email in ACCOUNTS:
            apply_account_to_session(verified_email)
            restored = True
        else:
            raw_likes = await prefs.get("cl_guest_likes")
            if isinstance(raw_likes, str) and raw_likes:
                for pid in json.loads(raw_likes):
                    if isinstance(pid, str):
                        liked_ids.add(pid)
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
