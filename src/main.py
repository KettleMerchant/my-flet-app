"""
Component Locator - Cloud Feed App built with Flet 1.x + Supabase Storage.

Features:
- Dark-themed Component Locator feed (search, create post, photo upload, likes,
  comments, map/location details, post options, and profile stats).
- Mobile/APK-safe native image picker (`ft.PickFiles` + `cancel_upload_on_window_blur=False`)
  syncing uploaded component photos permanently to Supabase Storage.
- Automatic persistence of posts, likes, and comments to Supabase Storage
  (with local JSON fallback when running offline in VS Code).
- Real-time cross-device feed sync via Flet PubSub.
- Render free-tier keep-alive background self-ping every 10 minutes.
"""

import json
import mimetypes
import os
import re
import shutil
import threading
import time
import urllib.parse
import urllib.request
import uuid
import flet as ft

try:
    from supabase import create_client, Client
except ImportError:
    create_client = None
    Client = object  # type: ignore

os.environ.setdefault("FLET_SECRET_KEY", "test-tunnel-secret-key-2026")

# ---------- Paths & Cloud Storage ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(TEMP_UPLOAD_FOLDER, exist_ok=True)
LOCAL_POSTS_FILE = os.path.join(BASE_DIR, "posts_data.json")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
BUCKET_NAME = "uploads"
REMOTE_POSTS_OBJECT = "_feed_posts.json"
REMOTE_SNAPSHOT_DIR = "_feed_snapshots"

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
CENTER = ft.Alignment(0, 0)

POSTS: list[dict] = []
NOTIFICATIONS: list[dict] = []
_STORE_LOCK = threading.Lock()


# ---------- Persistence ----------
def _normalize_posts(raw_list) -> list[dict]:
    if not isinstance(raw_list, list):
        return []
    cleaned = []
    for item in raw_list:
        if not isinstance(item, dict):
            continue
        item.setdefault("id", uuid.uuid4().hex)
        item.setdefault("username", "User")
        item.setdefault("meta", "Just now")
        item.setdefault("location", "")
        item.setdefault("badge", None)
        item.setdefault("image_src", None)
        item.setdefault("description", "")
        item.setdefault("labels", ["Component"])
        item.setdefault("price", "Negotiable")
        item.setdefault("liked", False)
        item.setdefault("likes", 0)
        item.setdefault("comment_list", [])
        item["comments"] = len(item["comment_list"])
        cleaned.append(item)
    return cleaned


def load_initial_posts():
    global POSTS
    loaded = None

    if supabase:
        # 1. Try primary upserted JSON file in Supabase Storage
        try:
            data = supabase.storage.from_(BUCKET_NAME).download(REMOTE_POSTS_OBJECT)
            if data:
                loaded = json.loads(data.decode("utf-8"))
        except Exception:
            pass

        # 2. Check fallback insert-only snapshots ifnewer or if primary wasn't available
        try:
            items = supabase.storage.from_(BUCKET_NAME).list(REMOTE_SNAPSHOT_DIR)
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
                    f"{REMOTE_SNAPSHOT_DIR}/{names[0]}"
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

    if loaded is None and os.path.exists(LOCAL_POSTS_FILE):
        try:
            with open(LOCAL_POSTS_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
        except Exception:
            loaded = None

    if isinstance(loaded, dict):
        POSTS = _normalize_posts(loaded.get("posts", []))
    elif isinstance(loaded, list):
        POSTS = _normalize_posts(loaded)
    else:
        POSTS = []


def _persist_worker(payload_bytes: bytes):
    with _STORE_LOCK:
        tmp_local = LOCAL_POSTS_FILE + ".tmp"
        try:
            with open(tmp_local, "wb") as f:
                f.write(payload_bytes)
            os.replace(tmp_local, LOCAL_POSTS_FILE)
        except Exception as ex:
            print(f"[storage] local save failed: {ex}", flush=True)

        if not supabase:
            return

        tmp_remote = os.path.join(TEMP_UPLOAD_FOLDER, f"_sync_{uuid.uuid4().hex}.json")
        try:
            with open(tmp_remote, "wb") as f:
                f.write(payload_bytes)

            try:
                with open(tmp_remote, "rb") as f:
                    supabase.storage.from_(BUCKET_NAME).upload(
                        path=REMOTE_POSTS_OBJECT,
                        file=f,
                        file_options={
                            "content-type": "application/json",
                            "upsert": "true",
                        },
                    )
            except Exception:
                # Fallback if bucket RLS allows INSERT + SELECT but not UPDATE
                snap_path = f"{REMOTE_SNAPSHOT_DIR}/{int(time.time() * 1000)}.json"
                with open(tmp_remote, "rb") as f:
                    supabase.storage.from_(BUCKET_NAME).upload(
                        path=snap_path,
                        file=f,
                        file_options={"content-type": "application/json"},
                    )
        except Exception as ex:
            print(f"[storage] supabase feed sync warning: {ex}", flush=True)
        finally:
            if os.path.exists(tmp_remote):
                try:
                    os.remove(tmp_remote)
                except OSError:
                    pass


def save_posts_async():
    snapshot = {
        "updated_at": time.time(),
        "posts": [
            {
                "id": p.get("id") or uuid.uuid4().hex,
                "username": p.get("username", "User"),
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
        target=_persist_worker, args=(payload_bytes,), daemon=True
    ).start()


load_initial_posts()


# ---------- UI helpers ----------
def pad(left=0, top=0, right=0, bottom=0):
    return ft.Padding(left=left, top=top, right=right, bottom=bottom)


def border_all(width, color):
    s = ft.BorderSide(width, color)
    return ft.Border(left=s, top=s, right=s, bottom=s)


def avatar(size=40, icon=None, on_click=None):
    return ft.Container(
        width=size,
        height=size,
        border_radius=size // 2,
        bgcolor=SURFACE,
        border=border_all(2, ACCENT),
        alignment=CENTER,
        ink=bool(on_click),
        on_click=on_click,
        content=ft.Icon(icon, color=ACCENT, size=24) if icon else None,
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


def pill_btn(label, on_click):
    return ft.Container(
        height=44,
        border_radius=22,
        bgcolor=ACCENT,
        alignment=CENTER,
        ink=True,
        on_click=on_click,
        content=ft.Text(label, size=15, weight=ft.FontWeight.W_700, color=ON_ACCENT),
    )


# ---------- Header & Navigation ----------
def build_header(on_search=None, on_profile=None, search_ref=None):
    search = field(
        hint="Search",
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
    return ft.Container(
        padding=pad(16, 16, 16, 12),
        content=ft.Row(
            [search, avatar(44, ft.Icons.PERSON_OUTLINE, on_profile)],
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

    name_row = [
        ft.Text(post["username"], size=15, weight=ft.FontWeight.W_600, color=TEXT)
    ]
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
                avatar(40),
                ft.Column(
                    [
                        ft.Row(name_row, spacing=8),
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
    media = (
        ft.Container(
            height=190,
            border_radius=16,
            bgcolor=PLACEHOLDER,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Image(
                src=post["image_src"],
                height=190,
                width=2000,
                fit=fit_cover,
                border_radius=16,
            ),
        )
        if post.get("image_src")
        else ft.Container(height=170, bgcolor=PLACEHOLDER, border_radius=16)
    )
    image = ft.Container(padding=pad(16, 0, 16, 0), content=media)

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
    return ft.Column([header, image, details, actions], spacing=12)


# ---------- App ----------
def main(page: ft.Page):
    page.title = "Component Locator"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG
    page.padding = 0
    page.window.width = 390
    page.window.height = 844

    profile = {
        "username": "You",
        "location": "Davao City",
        "bio": "Component hunter & builder",
    }
    liked_ids: set[str] = set()
    search_query = {"value": ""}
    search_ref = ft.Ref[ft.TextField]()

    # Active photo upload callback hooked up whenever the Create Post sheet is open
    upload_binding = {"on_progress": None, "on_done": None, "on_error": None}

    def on_upload_progress(e: ft.FilePickerUploadEvent):
        if e.error:
            cb = upload_binding.get("on_error")
            if cb:
                cb(f"Upload failed: {e.error}")
            return

        if e.progress is not None and 0.0 <= e.progress < 1.0:
            cb = upload_binding.get("on_progress")
            if cb:
                cb(f"Uploading {e.file_name}... {int(e.progress * 100)}%")
            return

        if e.progress == 1.0:
            local_path = os.path.join(TEMP_UPLOAD_FOLDER, e.file_name)
            safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", e.file_name) or "image.jpg"
            unique_name = f"{int(time.time())}_{safe_name}"
            content_type = mimetypes.guess_type(e.file_name)[0] or "image/jpeg"

            if supabase:
                try:
                    cb = upload_binding.get("on_progress")
                    if cb:
                        cb("Syncing photo to Supabase Cloud...")
                    with open(local_path, "rb") as f:
                        supabase.storage.from_(BUCKET_NAME).upload(
                            path=unique_name,
                            file=f,
                            file_options={"content-type": content_type},
                        )
                    public_url = supabase.storage.from_(BUCKET_NAME).get_public_url(
                        unique_name
                    )
                    if os.path.exists(local_path):
                        os.remove(local_path)
                    done_cb = upload_binding.get("on_done")
                    if done_cb:
                        done_cb(public_url, f"Photo uploaded: {safe_name}")
                except Exception as ex:
                    err_cb = upload_binding.get("on_error")
                    if err_cb:
                        err_cb(f"Supabase upload failed: {ex}")
            else:
                # Local development fallback (served from TEMP_UPLOAD_FOLDER assets_dir)
                try:
                    dest_path = os.path.join(TEMP_UPLOAD_FOLDER, unique_name)
                    if os.path.abspath(local_path) != os.path.abspath(dest_path):
                        shutil.move(local_path, dest_path)
                    done_cb = upload_binding.get("on_done")
                    if done_cb:
                        done_cb(f"/{unique_name}", f"Photo ready: {safe_name}")
                except Exception as ex:
                    err_cb = upload_binding.get("on_error")
                    if err_cb:
                        err_cb(f"Local file error: {ex}")

    async def start_selected_upload(files: list[ft.FilePickerFile]):
        if not files:
            cb = upload_binding.get("on_progress")
            if cb:
                cb("No photo selected.")
            return
        selected = files[0]
        cb = upload_binding.get("on_progress")
        if cb:
            cb(f"Uploading {selected.name}...")
        upload_url = page.get_upload_url(selected.name, expires=300)
        await file_picker.upload(
            [
                ft.FilePickerUploadFile(
                    id=selected.id,
                    name=selected.name,
                    upload_url=upload_url,
                )
            ]
        )

    async def on_files_picked(e: ft.FilePickerResultEvent):
        await start_selected_upload(e.files)

    file_picker = ft.FilePicker(
        on_result=on_files_picked,
        on_upload=on_upload_progress,
    )
    if file_picker not in page.services:
        page.services.append(file_picker)

    async def fallback_pick_photo(e):
        files = await file_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.IMAGE,
            cancel_upload_on_window_blur=False,
        )
        await start_selected_upload(files)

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
        page.show_dialog(
            ft.BottomSheet(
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
        )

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
                        content=ft.Column(
                            [
                                ft.Row(
                                    [
                                        ft.Text(
                                            c["author"],
                                            size=13,
                                            weight=ft.FontWeight.W_600,
                                            color=TEXT,
                                        ),
                                        ft.Text(c["meta"], size=12, color=MUTED),
                                    ],
                                    spacing=8,
                                ),
                                ft.Text(c["text"], size=14, color=TEXT_BODY),
                            ],
                            spacing=4,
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
                {"author": profile["username"], "meta": "Just now", "text": text}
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
        def delete_post(e):
            if post in POSTS:
                POSTS.remove(post)
            render_feed()
            feed.update()
            page.pop_dialog()
            broadcast_sync()

        show_sheet(
            "Post Options",
            [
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
                ),
            ],
            spacing=10,
        )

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

    render_feed()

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
        show_sheet("Notifications", [ft.ListView(controls=items, height=240, spacing=8)])

    def open_create_post(e):
        uploading_flag = {"busy": False}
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
        img = field("Or paste Image URL (optional)", "https://...")
        upload_note = ft.Text(
            "Cloud storage ready" if supabase else "Local storage mode",
            size=12,
            color=MUTED,
        )
        fit_cover = ft.BoxFit.COVER if hasattr(ft, "BoxFit") else "cover"
        preview_img = ft.Image(
            src="",
            height=130,
            width=2000,
            fit=fit_cover,
            border_radius=12,
        )
        preview_box = ft.Container(
            height=130,
            border_radius=12,
            bgcolor=PLACEHOLDER,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            visible=False,
            content=preview_img,
        )
        err = ft.Text("", size=12, color=ACCENT, visible=False)

        def set_progress(msg: str):
            uploading_flag["busy"] = msg.startswith("Uploading") or msg.startswith(
                "Syncing"
            )
            upload_note.value = msg
            upload_note.color = MUTED
            page.update()

        def set_done(url: str, msg: str):
            uploading_flag["busy"] = False
            img.value = url
            preview_img.src = url
            preview_box.visible = True
            upload_note.value = msg
            upload_note.color = BADGE_BG
            err.visible = False
            page.update()

        def set_error(msg: str):
            uploading_flag["busy"] = False
            upload_note.value = msg
            upload_note.color = ACCENT
            page.update()

        upload_binding["on_progress"] = set_progress
        upload_binding["on_done"] = set_done
        upload_binding["on_error"] = set_error

        if hasattr(ft, "PickFiles"):
            pick_btn = ft.Button(
                content="Upload Photo from Device",
                icon=ft.Icons.ADD_A_PHOTO_OUTLINED,
                bgcolor=SURFACE,
                color=TEXT,
                icon_color=ACCENT,
                height=44,
                action=ft.PickFiles(
                    file_picker,
                    allow_multiple=False,
                    file_type=ft.FilePickerFileType.IMAGE,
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
                on_click=fallback_pick_photo,
            )

        def submit(e):
            if uploading_flag["busy"]:
                err.value = "Please wait for the photo upload to finish."
                err.visible = True
                err.update()
                return
            text = (desc.value or "").strip()
            if not text:
                err.value, err.visible = "Please enter a description.", True
                err.update()
                return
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
                "meta": f"Just now · {place}" if place else "Just now",
                "location": place,
                "badge": None,
                "image_src": (img.value or "").strip() or None,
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
            upload_binding["on_progress"] = None
            upload_binding["on_done"] = None
            upload_binding["on_error"] = None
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
                img,
                err,
                pill_btn("Post", submit),
            ],
        )

    def open_profile(e):
        mine = [p for p in POSTS if p.get("username") == profile["username"]]
        cloud_label = (
            "Connected to Supabase Cloud"
            if supabase
            else "Local Storage Mode (set SUPABASE_URL & SUPABASE_KEY for cloud sync)"
        )
        cloud_chip = ft.Container(
            bgcolor=SURFACE,
            border_radius=10,
            padding=pad(10, 6, 10, 6),
            content=ft.Row(
                [
                    ft.Icon(
                        ft.Icons.CLOUD_DONE_OUTLINED
                        if supabase
                        else ft.Icons.CLOUD_OFF_OUTLINED,
                        color=BADGE_BG if supabase else MUTED,
                        size=16,
                    ),
                    ft.Text(cloud_label, size=12, color=MUTED, expand=True),
                ],
                spacing=8,
            ),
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
        uname = field("Username", value=profile["username"])
        loc = field("Location", value=profile["location"])
        bio = field(
            "Bio", value=profile["bio"], multiline=True, min_lines=2, max_lines=3
        )
        err = ft.Text("", size=12, color=ACCENT, visible=False)

        def save(e):
            name = (uname.value or "").strip()
            if not name:
                err.value, err.visible = "Username cannot be empty.", True
                err.update()
                return
            profile["username"] = name
            profile["location"] = (loc.value or "").strip()
            profile["bio"] = (bio.value or "").strip()
            page.pop_dialog()

        header = ft.Row(
            [
                avatar(44, ft.Icons.PERSON_OUTLINE),
                ft.Column(
                    [
                        ft.Text(
                            profile["username"],
                            size=16,
                            weight=ft.FontWeight.W_700,
                            color=TEXT,
                        ),
                        ft.Text(
                            profile["location"] or "No location", size=12, color=MUTED
                        ),
                    ],
                    spacing=2,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        show_sheet(
            header,
            [cloud_chip, stats, uname, loc, bio, err, pill_btn("Save Profile", save)],
        )

    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Column(
                [
                    build_header(
                        on_search=on_search,
                        on_profile=open_profile,
                        search_ref=search_ref,
                    ),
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
