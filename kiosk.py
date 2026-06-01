#!/usr/bin/env python3
"""
Retail Kiosk UI – PyQt5
Screens: Welcome → Product Selection → Order Review → Card/Cash Payment → Success/Failure
Run:  python kiosk.py
"""

import sys
from functools import partial

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QStackedWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QScrollArea, QFrame,
    QGraphicsDropShadowEffect, QSizePolicy, QSpacerItem,
)
from PyQt5.QtCore import Qt, QTimer, QRect, QPoint, QSize
from PyQt5.QtGui import (
    QFont, QColor, QPalette, QPainter, QBrush, QPen,
    QLinearGradient, QPainterPath, QRadialGradient,
)

# ── Palette ──────────────────────────────────────────────────────────────────
C_BLUE       = "#5B9BD5"
C_BLUE_H     = "#4A8ABF"
C_RED        = "#E8374A"
C_RED_H      = "#C82A3C"
C_GREEN      = "#27AE60"
C_GREEN_H    = "#219653"
C_DARK       = "#1A1A1A"
C_GRAY_BG    = "#F2F3F5"
C_LIGHT_BLUE = "#D6EAF8"   # header bands, table headers
C_CARD       = "#FFFFFF"
C_PILL_OFF   = "#DEDEDE"
C_SEP        = "#D0D0D0"
C_TEXT_MID   = "#555555"
C_TEXT_LIGHT = "#888888"

FF = "Segoe UI"            # Windows; degrades gracefully on Linux → system sans-serif


# ── Helpers ──────────────────────────────────────────────────────────────────
def mkfont(size: int, bold: bool = False) -> QFont:
    f = QFont(FF, size)
    f.setBold(bold)
    return f


def drop_shadow(widget, blur: int = 14, dy: int = 4, alpha: int = 30):
    eff = QGraphicsDropShadowEffect()
    eff.setBlurRadius(blur)
    eff.setOffset(0, dy)
    eff.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(eff)


def hline_widget() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"color: {C_SEP};")
    return f


def vline_widget() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.VLine)
    f.setStyleSheet(f"color: {C_SEP};")
    f.setFixedHeight(40)
    return f


# ── Product Catalogue ────────────────────────────────────────────────────────
PRODUCTS = [
    {"id": 1,  "name": "Pocket Tissue",   "price": 6_500,  "cat": "HYGIENE", "ico": "🧻"},
    {"id": 2,  "name": "Hand Sanitizer",  "price": 8_000,  "cat": "HYGIENE", "ico": "🧴"},
    {"id": 3,  "name": "Wet Wipes",       "price": 4_500,  "cat": "HYGIENE", "ico": "🫧"},
    {"id": 4,  "name": "Sunscreen SPF50", "price": 15_000, "cat": "BEAUTY",  "ico": "☀️"},
    {"id": 5,  "name": "Lip Balm",        "price": 5_500,  "cat": "BEAUTY",  "ico": "💄"},
    {"id": 6,  "name": "Face Serum",      "price": 22_000, "cat": "BEAUTY",  "ico": "✨"},
    {"id": 7,  "name": "Moisturizer",     "price": 18_000, "cat": "BEAUTY",  "ico": "🫙"},
    {"id": 8,  "name": "Toothbrush",      "price": 3_500,  "cat": "DENTAL",  "ico": "🪥"},
    {"id": 9,  "name": "Toothpaste",      "price": 4_500,  "cat": "DENTAL",  "ico": "🦷"},
]

CATEGORIES = ["ALL", "HYGIENE", "BEAUTY", "DENTAL"]


# ── Shopping Cart ────────────────────────────────────────────────────────────
class Cart:
    def __init__(self):
        self._d: dict[int, int] = {}

    def add(self, pid: int):
        self._d[pid] = self._d.get(pid, 0) + 1

    def dec(self, pid: int):
        if self._d.get(pid, 0) > 0:
            self._d[pid] -= 1
            if self._d[pid] == 0:
                del self._d[pid]

    def remove(self, pid: int):
        self._d.pop(pid, None)

    def qty(self, pid: int) -> int:
        return self._d.get(pid, 0)

    def total_qty(self) -> int:
        return sum(self._d.values())

    def total_price(self) -> int:
        total = 0
        for pid, q in self._d.items():
            p = _product(pid)
            if p:
                total += p["price"] * q
        return total

    def rows(self):
        """Yields (product_dict, quantity) pairs."""
        for pid, q in self._d.items():
            p = _product(pid)
            if p:
                yield p, q

    def is_empty(self) -> bool:
        return not bool(self._d)

    def clear(self):
        self._d.clear()


def _product(pid: int) -> dict | None:
    return next((p for p in PRODUCTS if p["id"] == pid), None)


# ════════════════════════════════════════════════════════════════════════════
#  Custom Painted Widgets
# ════════════════════════════════════════════════════════════════════════════

class WelcomeBg(QWidget):
    """Paints a soft sky-blue-to-white gradient + subtle decorative circles."""

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.00, QColor("#C8DFF2"))
        grad.setColorAt(0.45, QColor("#E3F0FA"))
        grad.setColorAt(1.00, QColor("#F0F4F8"))
        p.fillRect(self.rect(), QBrush(grad))

        p.setOpacity(0.12)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#5B9BD5"))
        p.drawEllipse(-100, -100, 380, 380)
        p.drawEllipse(self.width() - 260, self.height() - 360, 460, 460)
        p.drawEllipse(self.width() // 2 - 60, self.height() - 120, 180, 180)


class CircleIconLabel(QLabel):
    """Emoji/icon label rendered inside a solid-color circle."""

    def __init__(self, text: str, bg: str, size: int = 56, font_size: int = 22, parent=None):
        super().__init__(text, parent)
        self._bg = QColor(bg)
        self._sz = size
        self.setFixedSize(size, size)
        self.setFont(QFont("", font_size))
        self.setAlignment(Qt.AlignCenter)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(self._bg)
        p.drawEllipse(0, 0, self._sz, self._sz)
        super().paintEvent(_event)


# ════════════════════════════════════════════════════════════════════════════
#  Main Kiosk Window
# ════════════════════════════════════════════════════════════════════════════

class KioskWindow(QMainWindow):

    # Screen indices
    SCR_WELCOME  = 0
    SCR_PRODUCTS = 1
    SCR_REVIEW   = 2
    SCR_CARD     = 3
    SCR_CASH     = 4
    SCR_SUCCESS  = 5
    SCR_FAILURE  = 6

    INACTIVITY_SECS = 100
    REDIRECT_SECS   = 5

    def __init__(self):
        super().__init__()
        self.cart = Cart()
        self._active_cat = "ALL"

        self._timer_labels: list[QLabel] = []          # timer labels on each screen
        self._redir_labels: list[QLabel] = []          # redirect countdown labels

        # ── Timers ──
        self._idle_timer = QTimer(self)
        self._idle_timer.setInterval(1_000)
        self._idle_timer.timeout.connect(self._on_idle_tick)
        self._idle_secs = self.INACTIVITY_SECS

        self._redir_timer = QTimer(self)
        self._redir_timer.setInterval(1_000)
        self._redir_timer.timeout.connect(self._on_redir_tick)
        self._redir_secs = self.REDIRECT_SECS

        # ── Stack ──
        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        self._stack.addWidget(self._build_welcome())      # 0
        self._stack.addWidget(self._build_products())     # 1
        self._stack.addWidget(self._build_review())       # 2
        self._stack.addWidget(self._build_payment("Card Payment",
            "Please insert the card into the card slot\nwith the IC chip facing the correct direction.",
            "🏧",
            "Do not insert any foreign objects other than the card.\n\n"
            "If any attached objects or foreign materials are inserted together with\n"
            "the card, it may cause sensor malfunction or damage to the machine.",
        ))                                                # 3
        self._stack.addWidget(self._build_payment("Cash Payment",
            "Please insert cash into the cash slot.",
            "💴",
            "Only paper bills are accepted.\n\n"
            "Please do not insert foreign objects, damaged bills, folded bills,\n"
            "or wet bills, as this may cause malfunction or damage.",
        ))                                                # 4
        self._stack.addWidget(self._build_result(True))  # 5
        self._stack.addWidget(self._build_result(False)) # 6

        self.setWindowTitle("Kiosk")
        self.setMinimumSize(860, 1000)
        self._goto(self.SCR_WELCOME)

    # ─────────────────────────────────────────────────────────────────────────
    #  Navigation
    # ─────────────────────────────────────────────────────────────────────────

    def _goto(self, screen: int):
        self._stack.setCurrentIndex(screen)

        # Stop all timers first
        self._idle_timer.stop()
        self._redir_timer.stop()

        if screen in (self.SCR_PRODUCTS, self.SCR_REVIEW, self.SCR_CARD, self.SCR_CASH):
            self._idle_secs = self.INACTIVITY_SECS
            self._sync_timer_labels()
            self._idle_timer.start()

        elif screen in (self.SCR_SUCCESS, self.SCR_FAILURE):
            self._redir_secs = self.REDIRECT_SECS
            self._sync_redir_labels()
            self._redir_timer.start()

        # Refresh data-dependent screens
        if screen == self.SCR_PRODUCTS:
            self._refresh_order_panel()
        if screen == self.SCR_REVIEW:
            self._refresh_review()

    def _on_idle_tick(self):
        self._idle_secs -= 1
        self._sync_timer_labels()
        if self._idle_secs <= 0:
            self._idle_timer.stop()
            self.cart.clear()
            self._goto(self.SCR_WELCOME)

    def _on_redir_tick(self):
        self._redir_secs -= 1
        self._sync_redir_labels()
        if self._redir_secs <= 0:
            self._redir_timer.stop()
            self.cart.clear()
            self._goto(self.SCR_WELCOME)

    def _sync_timer_labels(self):
        for lbl in self._timer_labels:
            lbl.setText(
                f"Time Remaining:  "
                f"<span style='color:{C_RED}; font-weight:bold;'>{self._idle_secs}s</span>"
            )

    def _sync_redir_labels(self):
        for lbl in self._redir_labels:
            lbl.setText(f"Redirecting to homepage in {self._redir_secs}s")

    # ─────────────────────────────────────────────────────────────────────────
    #  Shared header bar
    # ─────────────────────────────────────────────────────────────────────────

    def _make_header(self, back_target: int) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(68)
        bar.setStyleSheet(f"""
            QWidget {{ background: {C_CARD}; }}
            QFrame  {{ color: {C_SEP}; }}
        """)

        lay = QHBoxLayout(bar)
        lay.setContentsMargins(24, 0, 24, 0)
        lay.setSpacing(0)

        back_btn = QPushButton("‹‹  Back")
        back_btn.setFont(mkfont(15, bold=True))
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent; border: none;
                color: {C_DARK}; padding: 0;
            }}
            QPushButton:hover {{ color: {C_BLUE}; }}
        """)
        back_btn.clicked.connect(lambda: self._goto(back_target))

        vl = QFrame()
        vl.setFrameShape(QFrame.VLine)
        vl.setFixedHeight(38)
        vl.setStyleSheet(f"color: {C_SEP};")

        timer_lbl = QLabel()
        timer_lbl.setFont(mkfont(15, bold=True))
        timer_lbl.setStyleSheet(f"color: {C_DARK};")
        timer_lbl.setTextFormat(Qt.RichText)
        self._timer_labels.append(timer_lbl)
        self._sync_timer_labels()

        sep_line = QFrame()
        sep_line.setFrameShape(QFrame.HLine)
        sep_line.setStyleSheet(f"color: {C_SEP};")

        lay.addWidget(back_btn)
        lay.addSpacing(16)
        lay.addWidget(vl)
        lay.addStretch()
        lay.addWidget(timer_lbl)

        wrapper = QWidget()
        wl = QVBoxLayout(wrapper)
        wl.setContentsMargins(0, 0, 0, 0)
        wl.setSpacing(0)
        wl.addWidget(bar)
        wl.addWidget(sep_line)
        return wrapper

    # ─────────────────────────────────────────────────────────────────────────
    #  Screen 0 – Welcome
    # ─────────────────────────────────────────────────────────────────────────

    def _build_welcome(self) -> QWidget:
        root = QWidget()

        rl = QVBoxLayout(root)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        # ── Top strip ──
        top = QWidget()
        top.setFixedHeight(60)
        top.setStyleSheet(f"background: rgba(255,255,255,0.82);")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(22, 0, 22, 0)

        help_btn = QPushButton("Help")
        help_btn.setFont(mkfont(14, bold=True))
        help_btn.setCursor(Qt.PointingHandCursor)
        help_btn.setStyleSheet(f"""
            QPushButton {{ background: transparent; border: none; color: {C_DARK}; }}
            QPushButton:hover {{ color: {C_BLUE}; }}
        """)

        flags_layout = QHBoxLayout()
        flags_layout.setSpacing(10)
        for flag in ("🇺🇸", "🇰🇷", "🇨🇳"):
            fb = QPushButton(flag)
            fb.setFixedSize(46, 46)
            fb.setFont(QFont("", 24))
            fb.setCursor(Qt.PointingHandCursor)
            fb.setStyleSheet("background: transparent; border: none; padding:0;")
            flags_layout.addWidget(fb)

        tl.addWidget(help_btn)
        tl.addStretch()
        tl.addLayout(flags_layout)

        # ── Gradient body ──
        body = WelcomeBg()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(50, 0, 50, 100)
        bl.setAlignment(Qt.AlignCenter)

        # Frosted card
        card = QWidget()
        card.setMaximumWidth(580)
        card.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        card.setStyleSheet(f"""
            QWidget {{
                background: rgba(255,255,255,0.87);
                border-radius: 26px;
            }}
        """)
        drop_shadow(card, blur=50, dy=10, alpha=45)

        cl = QVBoxLayout(card)
        cl.setContentsMargins(70, 56, 70, 56)
        cl.setSpacing(18)
        cl.setAlignment(Qt.AlignCenter)

        lbl_welcome = QLabel("Welcome!")
        lbl_welcome.setFont(mkfont(58, bold=True))
        lbl_welcome.setStyleSheet(f"color: {C_DARK}; background: transparent;")
        lbl_welcome.setAlignment(Qt.AlignCenter)

        lbl_touch = QLabel("Please Touch to Start")
        lbl_touch.setFont(mkfont(20))
        lbl_touch.setStyleSheet(f"color: {C_TEXT_MID}; background: transparent;")
        lbl_touch.setAlignment(Qt.AlignCenter)

        cl.addWidget(lbl_welcome)
        cl.addWidget(lbl_touch)

        bl.addWidget(card, alignment=Qt.AlignCenter)

        rl.addWidget(top)
        rl.addWidget(body, stretch=1)

        # Tap anywhere → products
        root.mousePressEvent = lambda _e: self._goto(self.SCR_PRODUCTS)
        return root

    # ─────────────────────────────────────────────────────────────────────────
    #  Screen 1 – Product Selection
    # ─────────────────────────────────────────────────────────────────────────

    def _build_products(self) -> QWidget:
        root = QWidget()
        root.setStyleSheet(f"background: {C_GRAY_BG};")
        rl = QVBoxLayout(root)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        # Header
        rl.addWidget(self._make_header(back_target=self.SCR_WELCOME))

        # Category pills
        pill_bar = QWidget()
        pill_bar.setFixedHeight(66)
        pill_bar.setStyleSheet(f"background: {C_GRAY_BG};")
        pbl = QHBoxLayout(pill_bar)
        pbl.setContentsMargins(18, 10, 18, 10)
        pbl.setSpacing(10)
        pbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self._cat_btns: dict[str, QPushButton] = {}
        for cat in CATEGORIES:
            btn = QPushButton(cat)
            btn.setFixedHeight(42)
            btn.setMinimumWidth(92)
            btn.setFont(mkfont(12, bold=True))
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(partial(self._set_category, cat))
            self._cat_btns[cat] = btn
            pbl.addWidget(btn)
        pbl.addStretch()
        self._refresh_pills()
        rl.addWidget(pill_bar)

        # Scrollable product grid
        self._prod_scroll = QScrollArea()
        self._prod_scroll.setWidgetResizable(True)
        self._prod_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._prod_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self._grid_host = QWidget()
        self._grid_host.setStyleSheet("background: transparent;")
        self._grid_layout = QGridLayout(self._grid_host)
        self._grid_layout.setContentsMargins(16, 12, 16, 12)
        self._grid_layout.setSpacing(14)
        self._prod_scroll.setWidget(self._grid_host)
        rl.addWidget(self._prod_scroll, stretch=1)
        self._rebuild_grid()

        # ── Bottom order panel ──
        bottom = QWidget()
        bottom.setFixedHeight(214)
        bottom.setStyleSheet(f"background: {C_CARD}; border-top: 1px solid {C_SEP};")
        bl = QHBoxLayout(bottom)
        bl.setContentsMargins(18, 12, 18, 10)
        bl.setSpacing(0)

        # Left – order list
        left_col = QWidget()
        left_col.setStyleSheet("background: transparent;")
        lcl = QVBoxLayout(left_col)
        lcl.setContentsMargins(0, 0, 12, 0)
        lcl.setSpacing(6)

        my_order = QLabel("My Order")
        my_order.setFont(mkfont(13, bold=True))
        my_order.setStyleSheet(f"color: {C_DARK};")
        lcl.addWidget(my_order)

        self._order_scroll = QScrollArea()
        self._order_scroll.setWidgetResizable(True)
        self._order_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._order_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self._order_list_host = QWidget()
        self._order_list_host.setStyleSheet("background: transparent;")
        self._order_list_vbox = QVBoxLayout(self._order_list_host)
        self._order_list_vbox.setContentsMargins(0, 0, 0, 0)
        self._order_list_vbox.setSpacing(3)
        self._order_list_vbox.addStretch()
        self._order_scroll.setWidget(self._order_list_host)
        lcl.addWidget(self._order_scroll, stretch=1)

        # Right – summary
        right_col = QWidget()
        right_col.setFixedWidth(155)
        right_col.setStyleSheet(f"background: transparent; border-left: 1px solid {C_SEP};")
        rcl = QVBoxLayout(right_col)
        rcl.setContentsMargins(16, 8, 0, 8)
        rcl.setAlignment(Qt.AlignCenter)
        rcl.setSpacing(6)

        for attr_name, label_text in [("_sum_qty_lbl", "Order Quantity"), ("_sum_amt_lbl", "Order Amount")]:
            lbl = QLabel(label_text)
            lbl.setFont(mkfont(11, bold=True))
            lbl.setStyleSheet(f"color: {C_DARK};")
            lbl.setAlignment(Qt.AlignCenter)
            rcl.addWidget(lbl)

            if "qty" in attr_name:
                val = QLabel("0")
                val.setFont(mkfont(26, bold=True))
                val.setStyleSheet(f"color: {C_DARK};")
            else:
                val = QLabel("0원")
                val.setFont(mkfont(16, bold=True))
                val.setStyleSheet(f"color: {C_RED};")
            val.setAlignment(Qt.AlignCenter)
            setattr(self, attr_name, val)
            rcl.addWidget(val)
            rcl.addSpacing(4)

        bl.addWidget(left_col, stretch=1)
        bl.addWidget(right_col)
        rl.addWidget(bottom)

        # Checkout button
        self._checkout_btn = QPushButton("Checkout")
        self._checkout_btn.setFixedHeight(62)
        self._checkout_btn.setFont(mkfont(19, bold=True))
        self._checkout_btn.setCursor(Qt.PointingHandCursor)
        self._checkout_btn.setStyleSheet(f"""
            QPushButton {{
                background: {C_RED};
                color: white;
                border: none;
                border-radius: 0px;
                letter-spacing: 1px;
            }}
            QPushButton:hover   {{ background: {C_RED_H}; }}
            QPushButton:pressed {{ background: #A02030; }}
        """)
        self._checkout_btn.clicked.connect(self._on_checkout)
        rl.addWidget(self._checkout_btn)

        return root

    # ── Product grid helpers ─────────────────────────────────────────────────

    def _rebuild_grid(self):
        while self._grid_layout.count():
            item = self._grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        filtered = [p for p in PRODUCTS if self._active_cat == "ALL" or p["cat"] == self._active_cat]
        cols = 3
        for idx, prod in enumerate(filtered):
            self._grid_layout.addWidget(self._make_product_card(prod), idx // cols, idx % cols)

    def _make_product_card(self, prod: dict) -> QWidget:
        card = QWidget()
        card.setObjectName("prodCard")
        card.setFixedHeight(200)
        card.setCursor(Qt.PointingHandCursor)
        card.setStyleSheet(f"""
            QWidget#prodCard {{
                background: {C_CARD};
                border-radius: 16px;
            }}
            QWidget#prodCard:hover {{
                background: #F8FBFF;
            }}
        """)
        drop_shadow(card, blur=12, dy=4, alpha=24)

        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(6)
        lay.setAlignment(Qt.AlignCenter)

        name_lbl = QLabel(prod["name"])
        name_lbl.setFont(mkfont(12, bold=True))
        name_lbl.setStyleSheet(f"color: {C_DARK}; background: transparent;")
        name_lbl.setAlignment(Qt.AlignCenter)
        name_lbl.setWordWrap(True)

        ico_lbl = QLabel(prod["ico"])
        ico_lbl.setFont(QFont("", 50))
        ico_lbl.setAlignment(Qt.AlignCenter)
        ico_lbl.setStyleSheet("background: transparent;")

        price_lbl = QLabel(f"₩{prod['price']:,}")
        price_lbl.setFont(mkfont(14, bold=True))
        price_lbl.setStyleSheet(f"color: {C_DARK}; background: transparent;")
        price_lbl.setAlignment(Qt.AlignCenter)

        lay.addWidget(name_lbl)
        lay.addWidget(ico_lbl, stretch=1)
        lay.addWidget(price_lbl)

        card.mousePressEvent = lambda _e, pid=prod["id"]: self._add_item(pid)
        return card

    def _set_category(self, cat: str):
        self._active_cat = cat
        self._refresh_pills()
        self._rebuild_grid()

    def _refresh_pills(self):
        for cat, btn in self._cat_btns.items():
            if cat == self._active_cat:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {C_BLUE};
                        color: white;
                        border-radius: 21px;
                        padding: 4px 22px;
                        border: none;
                    }}
                    QPushButton:hover {{ background: {C_BLUE_H}; }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {C_PILL_OFF};
                        color: #444;
                        border-radius: 21px;
                        padding: 4px 22px;
                        border: none;
                    }}
                    QPushButton:hover {{ background: #CCCCCC; }}
                """)

    # ── Cart / Order panel ────────────────────────────────────────────────────

    def _add_item(self, pid: int):
        self.cart.add(pid)
        self._refresh_order_panel()

    def _refresh_order_panel(self):
        # Remove all except the trailing stretch
        while self._order_list_vbox.count() > 1:
            item = self._order_list_vbox.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for prod, qty in self.cart.rows():
            row = self._make_order_row(prod, qty)
            self._order_list_vbox.insertWidget(self._order_list_vbox.count() - 1, row)

        self._sum_qty_lbl.setText(str(self.cart.total_qty()))
        self._sum_amt_lbl.setText(f"{self.cart.total_price():,}원")

    def _make_order_row(self, prod: dict, qty: int) -> QWidget:
        row = QWidget()
        row.setFixedHeight(34)
        row.setStyleSheet("background: transparent;")
        rl = QHBoxLayout(row)
        rl.setContentsMargins(0, 0, 6, 0)
        rl.setSpacing(5)

        name = QLabel(prod["name"])
        name.setFont(mkfont(11))
        name.setStyleSheet(f"color: {C_DARK};")
        name.setFixedWidth(115)

        minus = self._small_circle_btn("−", C_BLUE, C_BLUE_H)
        minus.clicked.connect(partial(self._change_qty, prod["id"], -1))

        qty_lbl = QLabel(str(qty))
        qty_lbl.setFont(mkfont(12, bold=True))
        qty_lbl.setStyleSheet(f"color: {C_DARK};")
        qty_lbl.setFixedWidth(24)
        qty_lbl.setAlignment(Qt.AlignCenter)

        plus = self._small_circle_btn("+", C_BLUE, C_BLUE_H)
        plus.clicked.connect(partial(self._change_qty, prod["id"], +1))

        price = QLabel(f"{prod['price'] * qty:,}")
        price.setFont(mkfont(11))
        price.setStyleSheet(f"color: {C_DARK};")
        price.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        delete = self._small_circle_btn("✕", C_RED, C_RED_H, size=24)
        delete.setFont(mkfont(9, bold=True))
        delete.clicked.connect(partial(self._remove_item, prod["id"]))

        rl.addWidget(name)
        rl.addWidget(minus)
        rl.addWidget(qty_lbl)
        rl.addWidget(plus)
        rl.addStretch()
        rl.addWidget(price)
        rl.addWidget(delete)
        return row

    def _small_circle_btn(self, text: str, bg: str, hover: str, size: int = 28) -> QPushButton:
        btn = QPushButton(text)
        btn.setFixedSize(size, size)
        btn.setFont(mkfont(13, bold=True))
        btn.setCursor(Qt.PointingHandCursor)
        r = size // 2
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {bg}; color: white;
                border-radius: {r}px; border: none;
            }}
            QPushButton:hover {{ background: {hover}; }}
        """)
        return btn

    def _change_qty(self, pid: int, delta: int):
        if delta > 0:
            self.cart.add(pid)
        else:
            self.cart.dec(pid)
        self._refresh_order_panel()

    def _remove_item(self, pid: int):
        self.cart.remove(pid)
        self._refresh_order_panel()

    def _on_checkout(self):
        if not self.cart.is_empty():
            self._goto(self.SCR_REVIEW)

    # ─────────────────────────────────────────────────────────────────────────
    #  Screen 2 – Order Review
    # ─────────────────────────────────────────────────────────────────────────

    def _build_review(self) -> QWidget:
        root = QWidget()
        root.setStyleSheet(f"background: {C_CARD};")
        rl = QVBoxLayout(root)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        rl.addWidget(self._make_header(back_target=self.SCR_PRODUCTS))

        content = QWidget()
        cl = QVBoxLayout(content)
        cl.setContentsMargins(44, 28, 44, 28)
        cl.setSpacing(18)

        # Title
        t1 = QLabel("Order Details and Payment")
        t1.setFont(mkfont(22, bold=True))
        t1.setStyleSheet(f"color: {C_DARK};")
        t1.setAlignment(Qt.AlignCenter)

        t2 = QLabel("Please check the order details and select a payment method.")
        t2.setFont(mkfont(13))
        t2.setStyleSheet(f"color: {C_TEXT_MID};")
        t2.setAlignment(Qt.AlignCenter)

        cl.addWidget(t1)
        cl.addWidget(t2)

        # Table header
        th = QWidget()
        th.setFixedHeight(48)
        th.setStyleSheet(f"background: {C_LIGHT_BLUE}; border-radius: 10px;")
        thl = QHBoxLayout(th)
        thl.setContentsMargins(22, 0, 22, 0)
        for col, stretch, align in [
            ("Item Name", 3, Qt.AlignLeft | Qt.AlignVCenter),
            ("Quantity",  1, Qt.AlignCenter),
            ("Price",     1, Qt.AlignCenter),
        ]:
            lbl = QLabel(col)
            lbl.setFont(mkfont(13, bold=True))
            lbl.setStyleSheet(f"color: {C_DARK}; background: transparent;")
            lbl.setAlignment(align)
            thl.addWidget(lbl, stretch=stretch)
        cl.addWidget(th)

        # Rows (scrollable)
        self._rev_scroll = QScrollArea()
        self._rev_scroll.setWidgetResizable(True)
        self._rev_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._rev_scroll.setMinimumHeight(160)
        self._rev_scroll.setMaximumHeight(280)
        self._rev_scroll.setStyleSheet(f"""
            QScrollArea {{
                border: 2px solid {C_SEP};
                border-radius: 12px;
                background: {C_CARD};
            }}
        """)

        self._rev_rows_host = QWidget()
        self._rev_rows_host.setStyleSheet(f"background: {C_CARD};")
        self._rev_rows_vbox = QVBoxLayout(self._rev_rows_host)
        self._rev_rows_vbox.setContentsMargins(0, 6, 0, 6)
        self._rev_rows_vbox.setSpacing(0)
        self._rev_rows_vbox.addStretch()
        self._rev_scroll.setWidget(self._rev_rows_host)
        cl.addWidget(self._rev_scroll, stretch=1)

        # Summary bar
        summary = QWidget()
        summary.setFixedHeight(82)
        summary.setStyleSheet(f"background: {C_LIGHT_BLUE}; border-radius: 12px;")
        sl = QHBoxLayout(summary)
        sl.setContentsMargins(50, 0, 50, 0)

        for attr, title in [("_rev_qty", "Order Quantity"), ("_rev_amt", "Order Amount")]:
            col = QVBoxLayout()
            col.setAlignment(Qt.AlignCenter)
            col.setSpacing(2)
            tl = QLabel(title)
            tl.setFont(mkfont(12, bold=True))
            tl.setStyleSheet(f"color: {C_DARK}; background: transparent;")
            tl.setAlignment(Qt.AlignCenter)
            vl = QLabel("0" if "qty" in attr else "0원")
            vl.setFont(mkfont(22, bold=True))
            vl.setStyleSheet(
                f"color: {C_DARK}; background: transparent;" if "qty" in attr
                else f"color: {C_RED}; background: transparent;"
            )
            vl.setAlignment(Qt.AlignCenter)
            setattr(self, attr, vl)
            col.addWidget(tl)
            col.addWidget(vl)
            sl.addLayout(col)
        cl.addWidget(summary)

        # Payment buttons
        pay_layout = QHBoxLayout()
        pay_layout.setSpacing(20)
        card_btn = self._make_pay_btn("💳", "Pay by Card")
        cash_btn = self._make_pay_btn("💵", "Pay by Cash")
        card_btn.clicked.connect(lambda: self._goto(self.SCR_CARD))
        cash_btn.clicked.connect(lambda: self._goto(self.SCR_CASH))
        pay_layout.addWidget(card_btn)
        pay_layout.addWidget(cash_btn)
        cl.addLayout(pay_layout)
        cl.addStretch()

        rl.addWidget(content, stretch=1)
        return root

    def _make_pay_btn(self, icon: str, label: str) -> QPushButton:
        btn = QPushButton()
        btn.setFixedHeight(118)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {C_CARD};
                border: 2px solid {C_SEP};
                border-radius: 16px;
            }}
            QPushButton:hover {{
                background: {C_LIGHT_BLUE};
                border-color: {C_BLUE};
            }}
        """)
        drop_shadow(btn, blur=8, dy=3, alpha=20)

        lay = QVBoxLayout(btn)
        lay.setAlignment(Qt.AlignCenter)
        lay.setSpacing(8)

        il = QLabel(icon)
        il.setFont(QFont("", 34))
        il.setAlignment(Qt.AlignCenter)
        il.setStyleSheet("background: transparent; border: none;")

        tl = QLabel(label)
        tl.setFont(mkfont(15, bold=True))
        tl.setAlignment(Qt.AlignCenter)
        tl.setStyleSheet(f"color: {C_DARK}; background: transparent; border: none;")

        lay.addWidget(il)
        lay.addWidget(tl)
        return btn

    def _refresh_review(self):
        while self._rev_rows_vbox.count() > 1:
            item = self._rev_rows_vbox.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for prod, qty in self.cart.rows():
            row = QWidget()
            row.setFixedHeight(52)
            row.setStyleSheet(f"background: transparent;")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(22, 0, 22, 0)

            for text, stretch, align in [
                (prod["name"],           3, Qt.AlignLeft | Qt.AlignVCenter),
                (str(qty),               1, Qt.AlignCenter),
                (f"{prod['price'] * qty:,}", 1, Qt.AlignCenter),
            ]:
                lbl = QLabel(text)
                lbl.setFont(mkfont(13))
                lbl.setStyleSheet(f"color: {C_DARK};")
                lbl.setAlignment(align)
                rl.addWidget(lbl, stretch=stretch)

            self._rev_rows_vbox.insertWidget(self._rev_rows_vbox.count() - 1, row)

        self._rev_qty.setText(str(self.cart.total_qty()))
        self._rev_amt.setText(f"{self.cart.total_price():,}원")

    # ─────────────────────────────────────────────────────────────────────────
    #  Screens 3 & 4 – Card / Cash Payment
    # ─────────────────────────────────────────────────────────────────────────

    def _build_payment(self, title: str, primary: str, icon: str, secondary: str) -> QWidget:
        root = QWidget()
        root.setStyleSheet(f"background: {C_CARD};")
        rl = QVBoxLayout(root)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        rl.addWidget(self._make_header(back_target=self.SCR_REVIEW))

        # Blue title band
        band = QWidget()
        band.setFixedHeight(78)
        band.setStyleSheet(f"background: {C_LIGHT_BLUE};")
        bl = QVBoxLayout(band)
        bl.setAlignment(Qt.AlignCenter)
        title_lbl = QLabel(title)
        title_lbl.setFont(mkfont(24, bold=True))
        title_lbl.setStyleSheet(f"color: {C_DARK};")
        title_lbl.setAlignment(Qt.AlignCenter)
        bl.addWidget(title_lbl)
        rl.addWidget(band)

        # Content
        content = QWidget()
        cl = QVBoxLayout(content)
        cl.setContentsMargins(60, 36, 60, 36)
        cl.setSpacing(22)
        cl.setAlignment(Qt.AlignTop | Qt.AlignHCenter)

        p_lbl = QLabel(primary)
        p_lbl.setFont(mkfont(15))
        p_lbl.setStyleSheet(f"color: {C_TEXT_MID};")
        p_lbl.setAlignment(Qt.AlignCenter)
        p_lbl.setWordWrap(True)
        cl.addWidget(p_lbl)

        # Icon box (placeholder for hardware image)
        icon_box = QWidget()
        icon_box.setFixedSize(360, 220)
        icon_box.setStyleSheet(f"background: {C_GRAY_BG}; border-radius: 18px;")
        ibl = QVBoxLayout(icon_box)
        ibl.setAlignment(Qt.AlignCenter)
        ico_lbl = QLabel(icon)
        ico_lbl.setFont(QFont("", 80))
        ico_lbl.setAlignment(Qt.AlignCenter)
        ico_lbl.setStyleSheet("background: transparent;")
        ibl.addWidget(ico_lbl)
        cl.addWidget(icon_box, alignment=Qt.AlignHCenter)

        s_lbl = QLabel(secondary)
        s_lbl.setFont(mkfont(13))
        s_lbl.setStyleSheet(f"color: {C_TEXT_LIGHT};")
        s_lbl.setAlignment(Qt.AlignCenter)
        s_lbl.setWordWrap(True)
        cl.addWidget(s_lbl)

        # ── Demo simulation row ──
        demo_row = QHBoxLayout()
        demo_row.setSpacing(16)

        ok_btn = QPushButton("✓  Simulate Success")
        ok_btn.setFixedHeight(50)
        ok_btn.setFont(mkfont(13, bold=True))
        ok_btn.setCursor(Qt.PointingHandCursor)
        ok_btn.setStyleSheet(f"""
            QPushButton {{
                background: {C_GREEN}; color: white;
                border-radius: 12px; border: none;
            }}
            QPushButton:hover {{ background: {C_GREEN_H}; }}
        """)
        ok_btn.clicked.connect(lambda: self._goto(self.SCR_SUCCESS))

        fail_btn = QPushButton("✕  Simulate Failure")
        fail_btn.setFixedHeight(50)
        fail_btn.setFont(mkfont(13, bold=True))
        fail_btn.setCursor(Qt.PointingHandCursor)
        fail_btn.setStyleSheet(f"""
            QPushButton {{
                background: {C_RED}; color: white;
                border-radius: 12px; border: none;
            }}
            QPushButton:hover {{ background: {C_RED_H}; }}
        """)
        fail_btn.clicked.connect(lambda: self._goto(self.SCR_FAILURE))

        demo_row.addWidget(ok_btn)
        demo_row.addWidget(fail_btn)
        cl.addLayout(demo_row)
        cl.addStretch()

        rl.addWidget(content, stretch=1)
        return root

    # ─────────────────────────────────────────────────────────────────────────
    #  Screens 5 & 6 – Success / Failure
    # ─────────────────────────────────────────────────────────────────────────

    def _build_result(self, success: bool) -> QWidget:
        root = QWidget()
        root.setStyleSheet(f"background: {C_GRAY_BG};")
        rl = QVBoxLayout(root)
        rl.setAlignment(Qt.AlignCenter)
        rl.setContentsMargins(60, 0, 60, 80)
        rl.setSpacing(0)

        # Card
        card = QWidget()
        card.setMaximumWidth(540)
        card.setStyleSheet(f"""
            QWidget {{
                background: {C_CARD};
                border-radius: 26px;
            }}
        """)
        drop_shadow(card, blur=36, dy=8, alpha=38)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(60, 52, 60, 52)
        cl.setSpacing(14)
        cl.setAlignment(Qt.AlignCenter)

        # Icon circle
        if success:
            icon_circle = CircleIconLabel("✓", C_GREEN, size=80, font_size=36)
            icon_circle.setText("✓")
            heading_text = "Payment Successful!"
            sub_text     = "Thank you for your payment."
        else:
            icon_circle = CircleIconLabel("!", C_RED, size=80, font_size=36)
            heading_text = "Payment Failed!"
            sub_text     = "An error occurred during the transaction."

        icon_circle.setAlignment(Qt.AlignCenter)

        heading = QLabel(heading_text)
        heading.setFont(mkfont(26, bold=True))
        heading.setStyleSheet(f"color: {C_DARK}; background: transparent;")
        heading.setAlignment(Qt.AlignCenter)

        sub = QLabel(sub_text)
        sub.setFont(mkfont(14))
        sub.setStyleSheet(f"color: {C_TEXT_MID}; background: transparent;")
        sub.setAlignment(Qt.AlignCenter)
        sub.setWordWrap(True)

        cl.addWidget(icon_circle, alignment=Qt.AlignCenter)
        cl.addWidget(heading)
        cl.addWidget(sub)

        rl.addWidget(card, alignment=Qt.AlignCenter)
        rl.addSpacing(36)

        redir_lbl = QLabel(f"Redirecting to homepage in {self.REDIRECT_SECS}s")
        redir_lbl.setFont(mkfont(14))
        redir_lbl.setStyleSheet(f"color: {C_TEXT_LIGHT};")
        redir_lbl.setAlignment(Qt.AlignCenter)
        self._redir_labels.append(redir_lbl)
        rl.addWidget(redir_lbl)

        return root


# ══════════════════════════════════════════════════════════════════════════════
#  Entry point
# ══════════════════════════════════════════════════════════════════════════════

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(f"""
        QWidget {{
            font-family: 'Segoe UI', 'Noto Sans CJK KR', 'Apple SD Gothic Neo', sans-serif;
        }}
        QScrollBar:vertical {{
            border: none;
            background: #E5E5E5;
            width: 7px;
            border-radius: 3px;
            margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background: #AAAAAA;
            border-radius: 3px;
            min-height: 20px;
        }}
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{ height: 0; }}
        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {{ background: none; }}
    """)

    win = KioskWindow()
    win.resize(920, 1100)
    win.setWindowTitle("Retail Kiosk")
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
