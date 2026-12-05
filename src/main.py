import mimetypes
import os
import re
import time
import threading
import urllib.request
import flet as ft
from supabase import create_client, Client

os.environ.setdefault("FLET_SECRET_KEY", "test-tunnel-secret-key-2026")

# Temporary staging folder on Render before pushing to Supabase
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(TEMP_UPLOAD_FOLDER, exist_ok=True)

# Supabase Credentials (loaded from Render Environment Variables)
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
BUCKET_NAME = "uploads"

supabase: Client | None = None
if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- Keep-alive (prevents Render free tier from sleeping) -------------------
# Render spins down free web services after ~15 minutes without inbound
# traffic. This background thread pings the app's own public URL every
# KEEP_ALIVE_INTERVAL seconds (default 600 = 10 min), so there is always
# "visitor" traffic and the service never goes idle.
# Render sets RENDER_EXTERNAL_URL automatically; KEEP_ALIVE_URL overrides it.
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


def main(page: ft.Page):
    page.title = "Flet + Supabase Cloud App"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 24
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    status_color = ft.Colors.GREEN if supabase else ft.Colors.ORANGE
    status_text = (
        "Connected to Supabase Storage!"
        if supabase
        else "Missing SUPABASE_URL / SUPABASE_KEY in Render Environment"
    )
    status_badge = ft.Text(status_text, color=status_color, weight=ft.FontWeight.BOLD)

    # 1. Image Upload & Permanent Preview
    upload_status = ft.Text("No image uploaded yet.", italic=True)
    image_preview = ft.Image(
        src="",
        width=280,
        height=280,
        fit=ft.BoxFit.CONTAIN,
        visible=False,
        border_radius=12,
    )

    def on_upload_progress(e: ft.FilePickerUploadEvent):
        if e.error:
            upload_status.value = f"Upload failed: {e.error}"
            upload_status.color = ft.Colors.RED
            page.update()
            return

        if e.progress is not None and 0.0 < e.progress < 1.0:
            upload_status.value = f"Uploading {e.file_name}... {int(e.progress * 100)}%"
            upload_status.color = None
            page.update()
            return

        if e.progress == 1.0:
            local_path = os.path.join(TEMP_UPLOAD_FOLDER, e.file_name)

            if not supabase:
                upload_status.value = "Error: Supabase credentials not configured."
                upload_status.color = ft.Colors.RED
                page.update()
                return

            try:
                upload_status.value = "Syncing to permanent cloud storage..."
                page.update()

                # Sanitize filename for Supabase keys (Android photos often contain spaces/parens)
                safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", e.file_name) or "image.jpg"
                unique_name = f"{int(time.time())}_{safe_name}"
                content_type = mimetypes.guess_type(e.file_name)[0] or "image/jpeg"

                with open(local_path, "rb") as f:
                    supabase.storage.from_(BUCKET_NAME).upload(
                        path=unique_name,
                        file=f,
                        file_options={"content-type": content_type},
                    )

                # Get permanent public URL from Supabase
                public_url = supabase.storage.from_(BUCKET_NAME).get_public_url(
                    unique_name
                )

                # Remove temporary file from Render
                if os.path.exists(local_path):
                    os.remove(local_path)

                upload_status.value = f"Saved permanently: {unique_name}"
                upload_status.color = ft.Colors.BLUE
                image_preview.src = public_url
                image_preview.visible = True
            except Exception as ex:
                upload_status.value = f"Supabase upload failed: {ex}"
                upload_status.color = ft.Colors.RED

            page.update()

    async def start_selected_upload(files: list[ft.FilePickerFile]):
        if not files:
            upload_status.value = "Upload cancelled."
            upload_status.color = None
            page.update()
            return

        selected_file = files[0]
        upload_status.value = f"Uploading {selected_file.name}..."
        upload_status.color = None
        page.update()

        upload_url = page.get_upload_url(selected_file.name, expires=300)
        await file_picker.upload(
            [
                ft.FilePickerUploadFile(
                    id=selected_file.id,
                    name=selected_file.name,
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

    async def pick_and_upload(e):
        files = await file_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.IMAGE,
            cancel_upload_on_window_blur=False,
        )
        await start_selected_upload(files)

    if hasattr(ft, "PickFiles"):
        upload_button = ft.Button(
            content="Pick & Upload Image",
            icon=ft.Icons.UPLOAD_FILE,
            action=ft.PickFiles(
                file_picker,
                allow_multiple=False,
                file_type=ft.FilePickerFileType.IMAGE,
                cancel_upload_on_window_blur=False,
            ),
        )
    else:
        upload_button = ft.Button(
            content="Pick & Upload Image",
            icon=ft.Icons.UPLOAD_FILE,
            on_click=pick_and_upload,
        )

    # 2. Live Text Sync
    msg_input = ft.TextField(
        label="Type a test message...",
        width=320,
        on_submit=lambda e: send_message(e),
    )
    chat_log = ft.Column(spacing=6)

    def send_message(e):
        if not msg_input.value.strip():
            return
        chat_log.controls.append(
            ft.Container(
                content=ft.Text(f"Received: {msg_input.value}"),
                padding=10,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                border_radius=8,
            )
        )
        msg_input.value = ""
        page.update()

    page.add(
        ft.Icon(ft.Icons.CLOUD_DONE, size=48, color=ft.Colors.BLUE),
        ft.Text("Flet + Supabase Cloud Storage", size=22, weight=ft.FontWeight.BOLD),
        status_badge,
        ft.Divider(height=20),
        ft.Text("1. Permanent Image Upload", size=16, weight=ft.FontWeight.W_600),
        upload_button,
        upload_status,
        image_preview,
        ft.Divider(height=20),
        ft.Text("2. Live Data Sync", size=16, weight=ft.FontWeight.W_600),
        ft.Row(
            [
                msg_input,
                ft.IconButton(icon=ft.Icons.SEND, on_click=send_message),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        chat_log,
    )


if __name__ == "__main__":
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
