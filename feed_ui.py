"""
Component Locator - Feed screen (first version) built with Flet.

Run:
    pip install flet
    flet run feed_ui.py        (or: python feed_ui.py)

Written for Flet 1.x. On older versions (0.28 and below) replace
ft.run(main) at the bottom with ft.app(target=main).
"""

import flet as ft

# ---------- Theme ----------
ACCENT = "#FF4D5E"          # red. Use "#3EE6F5" for the cyan version
ON_ACCENT = "#071014"       # text/icon color on top of the accent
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

# ---------- Sample data (replace with your backend / database) ----------
POSTS = [
    {
        "username": "Profile#1",
        "meta": "2 hours ago · Davao City",
        "badge": None,
        "image_src": None,  # e.g. "https://.../photo.jpg" or "images/gpu.png"
        "description": "Used RTX 4060 8GB graphics card, lightly used, "
                       "still under warranty. Box included.",
        "labels": ["GPU", "Used", "Nvidia"],
        "price": "₱18,990",
        "liked": True,
        "likes": 3,
        "comments": 2,
        "comment_list": [
            {
                "author": "TechBuyer",
                "meta": "1h ago",
                "text": "Is the receipt still available?",
            },
            {
                "author": "Profile#1",
                "meta": "45m ago",
                "text": "Yes, physical receipt and box included.",
            },
        ],
    },
    {
        "username": "KsMErchant",
        "meta": "Yesterday · Davao City",
        "badge": "#1 UPLOADER",
        "image_src": None,
        "description": "Arduino Uno R3 starter board with USB cable. "
                       "Brand new, ready to ship.",
        "labels": ["Boards", "New", "Arduino"],
        "price": "₱650",
        "liked": False,
        "likes": 10,
        "comments": 5,
        "comment_list": [
            {
                "author": "MakerDVO",
                "meta": "18h ago",
                "text": "Does this use the ATmega328P DIP chip?",
            },
            {
                "author": "KsMErchant",
                "meta": "16h ago",
                "text": "Yes, standard Uno R3 DIP with USB-B cable.",
            },
            {
                "author": "StudentDev",
                "meta": "12h ago",
                "text": "Available for meetup?",
            },
            {
                "author": "KsMErchant",
                "meta": "10h ago",
                "text": "Yes, around downtown Davao.",
            },
            {
                "author": "ElectroHub",
                "meta": "5h ago",
                "text": "Solid deal!",
            },
        ],
    },
]


# ---------- Small helpers ----------
def padding(left=0, top=0, right=0, bottom=0):
    return ft.Padding(left=left, top=top, right=right, bottom=bottom)


def border_all(width, color):
    side = ft.BorderSide(width, color)
    return ft.Border(left=side, top=side, right=side, bottom=side)


def border_top(color):
    return ft.Border(top=ft.BorderSide(1, color))


# ---------- Header ----------
def build_header(on_search=None, on_profile=None):
    search = ft.TextField(
        hint_text="Search",
        hint_style=ft.TextStyle(color=MUTED),
        prefix_icon=ft.Icons.SEARCH,
        filled=True,
        bgcolor=SURFACE,
        border=ft.InputBorder.NONE,
        border_radius=22,
        height=44,
        text_size=15,
        color=TEXT,
        content_padding=padding(left=16, right=16),
        expand=True,
        on_submit=on_search,
    )

    profile = ft.Container(
        width=44,
        height=44,
        border_radius=22,
        bgcolor=SURFACE,
        border=border_all(2, ACCENT),
        alignment=CENTER,
        content=ft.Icon(ft.Icons.PERSON_OUTLINE, color=ACCENT, size=24),
        ink=True,
        on_click=on_profile,
    )

    return ft.Container(
        padding=padding(left=16, top=16, right=16, bottom=12),
        content=ft.Row(
            [search, profile],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


# ---------- Post card ----------
def build_post(post, on_map=None, on_comments=None, on_more=None):
    state = {"liked": post["liked"], "likes": post["likes"]}

    # Avatar
    avatar = ft.Container(
        width=40,
        height=40,
        border_radius=20,
        bgcolor=SURFACE,
        border=border_all(2, ACCENT),
    )

    # Username (+ optional badge)
    name_row_controls = [
        ft.Text(post["username"], size=15, weight=ft.FontWeight.W_600, color=TEXT)
    ]
    if post.get("badge"):
        name_row_controls.append(
            ft.Container(
                bgcolor=BADGE_BG,
                border_radius=10,
                padding=padding(left=8, top=3, right=8, bottom=3),
                content=ft.Text(
                    post["badge"],
                    size=11,
                    weight=ft.FontWeight.W_700,
                    color=BADGE_TEXT,
                ),
            )
        )

    header = ft.Container(
        padding=padding(left=16, right=16),
        content=ft.Row(
            [
                avatar,
                ft.Column(
                    [
                        ft.Row(name_row_controls, spacing=8),
                        ft.Text(post["meta"], size=13, color=MUTED),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.IconButton(
                    icon=ft.Icons.MORE_HORIZ,
                    icon_color=MUTED,
                    icon_size=24,
                    tooltip="More options",
                    on_click=on_more,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    # Image (or placeholder)
    if post.get("image_src"):
        media = ft.Image(
            src=post["image_src"], height=170, fit="cover", border_radius=16
        )
    else:
        media = ft.Container(height=170, bgcolor=PLACEHOLDER, border_radius=16)
    image = ft.Container(padding=padding(left=16, right=16), content=media)

    # Description, labels and price
    labels = ft.Row(
        [
            ft.Container(
                bgcolor=SURFACE,
                border_radius=6,
                padding=padding(left=8, top=4, right=8, bottom=4),
                content=ft.Text(
                    label, size=12, weight=ft.FontWeight.W_600, color=ACCENT
                ),
            )
            for label in post["labels"]
        ],
        spacing=6,
    )
    details = ft.Container(
        padding=padding(left=16, right=16),
        content=ft.Column(
            [
                ft.Text(post["description"], size=15, color=TEXT_BODY),
                ft.Row(
                    [
                        labels,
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

    # Actions: like, comment, map
    like_btn = ft.IconButton(icon_size=24)
    like_count = ft.Text(size=14, weight=ft.FontWeight.W_600)

    def refresh_like():
        color = ACCENT if state["liked"] else ICON
        like_btn.icon = (
            ft.Icons.FAVORITE if state["liked"] else ft.Icons.FAVORITE_BORDER
        )
        like_btn.icon_color = color
        like_count.value = str(state["likes"])
        like_count.color = color

    def toggle_like(e):
        state["liked"] = not state["liked"]
        state["likes"] += 1 if state["liked"] else -1
        refresh_like()
        like_btn.update()
        like_count.update()

    like_btn.on_click = toggle_like
    refresh_like()

    comment_count = ft.Text(
        str(post["comments"]),
        size=14,
        weight=ft.FontWeight.W_600,
        color=ICON,
    )

    def refresh_comments():
        comment_count.value = str(post["comments"])
        comment_count.update()

    comments = ft.Row(
        [
            ft.IconButton(
                icon=ft.Icons.CHAT_BUBBLE_OUTLINE,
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
        padding=padding(left=8, top=8, right=8, bottom=8),
        on_click=on_map,
        content=ft.Row(
            [
                ft.Icon(ft.Icons.PLACE_OUTLINED, color=ICON, size=24),
                ft.Text("Map", size=14, weight=ft.FontWeight.W_600, color=ICON),
            ],
            spacing=6,
        ),
    )

    actions = ft.Container(
        padding=padding(left=8, right=8),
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


# ---------- Bottom navigation ----------
def build_nav(on_home=None, on_search=None, on_create=None,
              on_notifications=None, on_profile=None):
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
        border=border_top(NAV_BORDER),
        content=ft.Row(
            [
                nav_icon(ft.Icons.HOME_OUTLINED, "Home", on_home, active=True),
                nav_icon(ft.Icons.SEARCH, "Search", on_search),
                create,
                nav_icon(ft.Icons.NOTIFICATIONS_NONE, "Notifications", on_notifications),
                nav_icon(ft.Icons.PERSON_OUTLINE, "Profile", on_profile),
            ],
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


# ---------- App ----------
def main(page: ft.Page):
    page.title = "Component Locator"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG
    page.padding = 0

    # Phone-sized window on desktop (ignored on mobile / web)
    page.window.width = 390
    page.window.height = 844

    def styled_field(label, hint_text="", value="", multiline=False, min_lines=1,
                     max_lines=1):
        return ft.TextField(
            label=label,
            hint_text=hint_text,
            value=value,
            multiline=multiline,
            min_lines=min_lines,
            max_lines=max_lines,
            filled=True,
            bgcolor=SURFACE,
            border=ft.InputBorder.NONE,
            border_radius=12,
            text_size=14,
            color=TEXT,
            label_style=ft.TextStyle(color=MUTED),
            hint_style=ft.TextStyle(color=MUTED),
        )

    def open_comments(post, refresh_post_count):
        comment_list = post.setdefault("comment_list", [])
        title_text = ft.Text(
            f"Comments ({len(comment_list)})",
            size=16,
            weight=ft.FontWeight.W_700,
            color=TEXT,
        )
        comments_view = ft.ListView(height=260, spacing=10)

        def render_comments():
            title_text.value = f"Comments ({len(comment_list)})"
            if not comment_list:
                comments_view.controls = [
                    ft.Container(
                        padding=padding(top=24, bottom=24),
                        alignment=CENTER,
                        content=ft.Text(
                            "No comments yet. Be the first to comment!",
                            size=13,
                            color=MUTED,
                        ),
                    )
                ]
            else:
                comments_view.controls = [
                    ft.Container(
                        bgcolor=SURFACE,
                        border_radius=12,
                        padding=padding(left=12, top=10, right=12, bottom=10),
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
                                        ft.Text(
                                            c["meta"],
                                            size=12,
                                            color=MUTED,
                                        ),
                                    ],
                                    spacing=8,
                                ),
                                ft.Text(c["text"], size=14, color=TEXT_BODY),
                            ],
                            spacing=4,
                        ),
                    )
                    for c in comment_list
                ]

        comment_input = ft.TextField(
            hint_text="Write a comment...",
            hint_style=ft.TextStyle(color=MUTED),
            filled=True,
            bgcolor=SURFACE,
            border=ft.InputBorder.NONE,
            border_radius=20,
            text_size=14,
            color=TEXT,
            content_padding=padding(left=14, right=14),
            expand=True,
        )

        def add_comment(e):
            text = (comment_input.value or "").strip()
            if not text:
                return
            comment_list.append(
                {"author": "You", "meta": "Just now", "text": text}
            )
            post["comments"] = len(comment_list)
            comment_input.value = ""
            render_comments()
            title_text.update()
            comments_view.update()
            comment_input.update()
            refresh_post_count()

        comment_input.on_submit = add_comment
        render_comments()

        sheet = ft.BottomSheet(
            bgcolor=NAV_BG,
            show_drag_handle=True,
            scrollable=True,
            content=ft.Container(
                padding=padding(left=16, top=4, right=16, bottom=16),
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                title_text,
                                ft.IconButton(
                                    icon=ft.Icons.CLOSE,
                                    icon_color=MUTED,
                                    on_click=lambda e: page.pop_dialog(),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        comments_view,
                        ft.Row(
                            [
                                comment_input,
                                ft.IconButton(
                                    icon=ft.Icons.SEND_ROUNDED,
                                    icon_color=ACCENT,
                                    tooltip="Send",
                                    on_click=add_comment,
                                ),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                    ],
                    spacing=12,
                    tight=True,
                ),
            ),
        )
        page.show_dialog(sheet)

    def make_post(post):
        return build_post(post, on_comments=open_comments)

    feed = ft.ListView(
        controls=[make_post(p) for p in POSTS],
        expand=True,
        spacing=20,
        padding=padding(top=4, bottom=16),
    )

    def open_create_post(e):
        desc_field = styled_field(
            "Description",
            hint_text="Describe the component...",
            multiline=True,
            min_lines=3,
            max_lines=5,
        )
        price_field = styled_field("Price", hint_text="e.g. ₱1,500")
        labels_field = styled_field(
            "Tags (comma-separated)", hint_text="e.g. GPU, Used, Nvidia"
        )
        location_field = styled_field("Location", value="Davao City")
        image_field = styled_field(
            "Image URL or path (optional)",
            hint_text="https://... or images/item.png",
        )
        error_text = ft.Text("", size=12, color=ACCENT, visible=False)

        def submit_post(e):
            description = (desc_field.value or "").strip()
            if not description:
                error_text.value = "Please enter a description."
                error_text.visible = True
                error_text.update()
                return

            raw_labels = (labels_field.value or "").split(",")
            labels = [lbl.strip() for lbl in raw_labels if lbl.strip()]
            if not labels:
                labels = ["Component"]

            price = (price_field.value or "").strip() or "Negotiable"
            location = (location_field.value or "").strip()
            meta = f"Just now · {location}" if location else "Just now"
            image_src = (image_field.value or "").strip() or None

            new_post = {
                "username": "You",
                "meta": meta,
                "badge": None,
                "image_src": image_src,
                "description": description,
                "labels": labels,
                "price": price,
                "liked": False,
                "likes": 0,
                "comments": 0,
                "comment_list": [],
            }
            POSTS.insert(0, new_post)
            feed.controls.insert(0, make_post(new_post))
            feed.update()
            page.pop_dialog()

        post_btn = ft.Container(
            height=44,
            border_radius=22,
            bgcolor=ACCENT,
            alignment=CENTER,
            ink=True,
            on_click=submit_post,
            content=ft.Text(
                "Post", size=15, weight=ft.FontWeight.W_700, color=ON_ACCENT
            ),
        )

        sheet = ft.BottomSheet(
            bgcolor=NAV_BG,
            show_drag_handle=True,
            scrollable=True,
            content=ft.Container(
                padding=padding(left=16, top=4, right=16, bottom=16),
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(
                                    "Create Post",
                                    size=16,
                                    weight=ft.FontWeight.W_700,
                                    color=TEXT,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.CLOSE,
                                    icon_color=MUTED,
                                    on_click=lambda e: page.pop_dialog(),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        desc_field,
                        ft.Row(
                            [
                                ft.Container(content=price_field, expand=True),
                                ft.Container(content=location_field, expand=True),
                            ],
                            spacing=10,
                        ),
                        labels_field,
                        image_field,
                        error_text,
                        post_btn,
                    ],
                    spacing=10,
                    tight=True,
                ),
            ),
        )
        page.show_dialog(sheet)

    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Column(
                [build_header(), feed, build_nav(on_create=open_create_post)],
                spacing=0,
                expand=True,
            ),
        )
    )


if __name__ == "__main__":
    ft.run(main)
