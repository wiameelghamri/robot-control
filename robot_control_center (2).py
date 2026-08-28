#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Robot Control Center v6.0
IHM de pilotage robot - PySide6

Dependance :  pip install PySide6
Lancement   :  python robot_control_center.py

Points d'accroche pour brancher ta partie metier (cherche "TODO") :
  - VideoView.show_frame(qimage) : afficher un flux camera
  - RobotControlCenter._on_joystick(x, y)
  - RobotControlCenter._on_arm(action)
  - RobotControlCenter._on_power(state)
  - RobotControlCenter._on_estop()
"""

import sys
from datetime import datetime

from PySide6.QtCore import (
    Qt, QPointF, QRectF, QEasingCurve, QPropertyAnimation, Property, Signal
)
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QImage, QPixmap
from PySide6.QtWidgets import (
    QAbstractButton, QApplication, QFrame, QGraphicsDropShadowEffect, QGridLayout,
    QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QSizePolicy, QSlider,
    QVBoxLayout, QWidget
)

# ---------------------------------------------------------------------------
# Palettes
# ---------------------------------------------------------------------------
THEME = "light"          # "light" ou "dark"

PALETTES = {
    "dark": {
        "BG": "#15151f", "CARD": "#26263a", "CARD_LIGHT": "#2f2f46",
        "CARD_HOVER": "#3a3a55", "CARD_PRESSED": "#262639",
        "CARD_DISABLED": "#2b2b3f",
        "BORDER": "#3a3a54", "BORDER_DISABLED": "#33334a",
        "TEXT": "#e8e8f2", "TEXT_DIM": "#8f8fa8", "TEXT_OFF": "#5c5c74",
        "GREEN": "#1fdc78", "GREEN_DIM": "#17a35c",
        "RED": "#f0352f", "RED_HOVER": "#ff453e", "RED_PRESSED": "#c42a25",
        "RING": "#7a7a90", "RING_OFF": "#4a4a60",
        "TRACK_OFF": "#4a4a60", "KNOB": "#f2f2f7",
        "GROOVE": "#4a4a60", "HANDLE": "#e8e8f2", "HANDLE_OFF": "#6a6a80",
        "CONSOLE_BG": "#1c1c2a", "CONSOLE_FG": "#c8d2dc",
        "VIDEO_BG": "#000000", "VIDEO_FG": "#e8e8f2", "VIDEO_FG_DIM": "#8f8fa8",
        "SHADOW": None,
    },
    "light": {
        "BG": "#eef1f6", "CARD": "#ffffff", "CARD_LIGHT": "#f3f6fa",
        "CARD_HOVER": "#e7ecf3", "CARD_PRESSED": "#dde4ee",
        "CARD_DISABLED": "#f2f4f8",
        "BORDER": "#d5dbe4", "BORDER_DISABLED": "#e2e7ee",
        "TEXT": "#1b2532", "TEXT_DIM": "#66738a", "TEXT_OFF": "#aab3c0",
        "GREEN": "#009e5c", "GREEN_DIM": "#8fd4b4",
        "RED": "#dc2f26", "RED_HOVER": "#ef4136", "RED_PRESSED": "#b21f18",
        "RING": "#d3dae5", "RING_OFF": "#e2e7ee",
        "TRACK_OFF": "#c8d0dc", "KNOB": "#ffffff",
        "GROOVE": "#d8dee8", "HANDLE": "#ffffff", "HANDLE_OFF": "#c8d0dc",
        "CONSOLE_BG": "#f7f9fc", "CONSOLE_FG": "#33404f",
        "VIDEO_BG": "#10141a", "VIDEO_FG": "#e8ecf2", "VIDEO_FG_DIM": "#8b96a8",
        "SHADOW": "#b6c2d2",
    },
}

_P = PALETTES[THEME]

BG              = _P["BG"]
CARD            = _P["CARD"]
CARD_LIGHT      = _P["CARD_LIGHT"]
CARD_HOVER      = _P["CARD_HOVER"]
CARD_PRESSED    = _P["CARD_PRESSED"]
CARD_DISABLED   = _P["CARD_DISABLED"]
BORDER          = _P["BORDER"]
BORDER_DISABLED = _P["BORDER_DISABLED"]
TEXT            = _P["TEXT"]
TEXT_DIM        = _P["TEXT_DIM"]
TEXT_OFF        = _P["TEXT_OFF"]
GREEN           = _P["GREEN"]
GREEN_DIM       = _P["GREEN_DIM"]
RED             = _P["RED"]
RED_HOVER       = _P["RED_HOVER"]
RED_PRESSED     = _P["RED_PRESSED"]
RING            = _P["RING"]
RING_OFF        = _P["RING_OFF"]
TRACK_OFF       = _P["TRACK_OFF"]
KNOB            = _P["KNOB"]
GROOVE          = _P["GROOVE"]
HANDLE          = _P["HANDLE"]
HANDLE_OFF      = _P["HANDLE_OFF"]
CONSOLE_BG      = _P["CONSOLE_BG"]
CONSOLE_FG      = _P["CONSOLE_FG"]
VIDEO_BG        = _P["VIDEO_BG"]
VIDEO_FG        = _P["VIDEO_FG"]
VIDEO_FG_DIM    = _P["VIDEO_FG_DIM"]
SHADOW          = _P["SHADOW"]


def apply_theme(name):
    """Bascule la palette active. Les widgets relisent ces globales au repaint."""
    global THEME
    THEME = name
    globals().update(PALETTES[name])

MONO = "Consolas, 'DejaVu Sans Mono', 'Courier New', monospace"

def build_stylesheet():
    return f"""
QWidget#root {{
    background-color: {BG};
}}
QLabel {{
    color: {TEXT};
    background: transparent;
}}
QFrame#card {{
    background-color: {CARD};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QFrame#videoCard {{
    background-color: {VIDEO_BG};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QLabel#appTitle {{
    font-size: 21px;
    font-weight: 700;
    letter-spacing: 1px;
}}
QLabel#cardTitle {{
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    color: {TEXT};
}}
QLabel#switchLabel {{
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}}
QPushButton#mode {{
    background-color: {CARD_LIGHT};
    border: 1px solid {BORDER};
    border-radius: 8px;
    color: {TEXT};
    font-size: 12px;
    padding: 9px 18px;
}}
QPushButton#mode:hover {{
    background-color: {CARD_HOVER};
}}
QPushButton#mode:pressed {{
    background-color: {CARD_PRESSED};
}}
QPushButton#arm {{
    background-color: {CARD_LIGHT};
    border: 1px solid {BORDER};
    border-radius: 8px;
    color: {TEXT};
    font-size: 13px;
}}
QPushButton#arm:hover {{
    background-color: {CARD_HOVER};
}}
QPushButton#arm:pressed {{
    background-color: {CARD_PRESSED};
}}
QPushButton#arm:disabled {{
    background-color: {CARD_DISABLED};
    border: 1px solid {BORDER_DISABLED};
    color: {TEXT_OFF};
}}
QPushButton#estop {{
    background-color: {RED};
    border: none;
    border-radius: 12px;
    color: #ffffff;
    font-size: 16px;
    font-weight: 700;
}}
QPushButton#estop:hover {{
    background-color: {RED_HOVER};
}}
QPushButton#estop:pressed {{
    background-color: {RED_PRESSED};
}}
QPlainTextEdit#console {{
    background-color: {CONSOLE_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    color: {CONSOLE_FG};
    padding: 6px 8px;
}}
QSlider::groove:horizontal {{
    height: 5px;
    background: {GROOVE};
    border-radius: 2px;
}}
QSlider::sub-page:horizontal {{
    background: {GREEN};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {HANDLE};
    border: 1px solid {BORDER};
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}}
QSlider::handle:horizontal:disabled {{
    background: {HANDLE_OFF};
}}
QSlider::sub-page:horizontal:disabled {{
    background: {GROOVE};
}}
"""


# ---------------------------------------------------------------------------
# Widgets personnalises
# ---------------------------------------------------------------------------
class ToggleSwitch(QAbstractButton):
    """Interrupteur type 'switch' anime."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(44, 22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._offset = 0.0
        self._anim = QPropertyAnimation(self, b"offset", self)
        self._anim.setDuration(150)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self.toggled.connect(self._animate)

    def _animate(self, checked):
        self._anim.stop()
        self._anim.setStartValue(self._offset)
        self._anim.setEndValue(1.0 if checked else 0.0)
        self._anim.start()

    def get_offset(self):
        return self._offset

    def set_offset(self, value):
        self._offset = value
        self.update()

    offset = Property(float, get_offset, set_offset)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)

        h = self.height()
        track_off = QColor(TRACK_OFF)
        track_on = QColor(GREEN)
        r = self._offset
        track = QColor(
            int(track_off.red() + (track_on.red() - track_off.red()) * r),
            int(track_off.green() + (track_on.green() - track_off.green()) * r),
            int(track_off.blue() + (track_on.blue() - track_off.blue()) * r),
        )
        p.setBrush(track)
        p.drawRoundedRect(QRectF(0, 0, self.width(), h), h / 2, h / 2)

        d = h - 6
        x = 3 + self._offset * (self.width() - d - 6)
        p.setBrush(QColor(KNOB))
        p.drawEllipse(QRectF(x, 3, d, d))


class CircularGauge(QWidget):
    """Jauge circulaire : anneau de progression + valeur au centre."""

    def __init__(self, caption="Vitesse", parent=None):
        super().__init__(parent)
        self._value = 0.0
        self._caption = caption
        self.setMinimumSize(150, 150)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def getValue(self):
        return self._value

    def setValue(self, value):
        self._value = max(0.0, min(100.0, float(value)))
        self.update()

    value = Property(float, getValue, setValue)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height())
        thickness = max(6.0, side * 0.055)
        m = thickness / 2 + 2
        rect = QRectF(
            (self.width() - side) / 2 + m,
            (self.height() - side) / 2 + m,
            side - 2 * m,
            side - 2 * m,
        )

        # anneau de fond
        pen = QPen(QColor(RING), thickness)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(rect, 0, 360 * 16)

        # arc de progression (depart en haut, sens horaire)
        if self._value > 0:
            pen.setColor(QColor(GREEN))
            p.setPen(pen)
            p.drawArc(rect, 90 * 16, -int(360 * 16 * self._value / 100.0))

        # textes centraux
        cy = rect.center().y()
        p.setPen(QColor(TEXT_DIM))
        f = QFont(self.font())
        f.setPointSize(9)
        p.setFont(f)
        p.drawText(
            QRectF(rect.left(), cy - side * 0.16, rect.width(), side * 0.14),
            Qt.AlignmentFlag.AlignCenter,
            self._caption,
        )

        p.setPen(QColor(GREEN))
        f.setPointSize(max(12, int(side * 0.12)))
        f.setBold(True)
        p.setFont(f)
        p.drawText(
            QRectF(rect.left(), cy - side * 0.04, rect.width(), side * 0.2),
            Qt.AlignmentFlag.AlignCenter,
            f"{self._value:.0f} %",
        )


class Joystick(QWidget):
    """Joystick 2D : renvoie x et y normalises entre -1.0 et 1.0."""

    moved = Signal(float, float)
    released = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._knob = QPointF(0.0, 0.0)   # decalage en pixels depuis le centre
        self._dragging = False
        self.setMinimumSize(160, 160)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    # -- geometrie ----------------------------------------------------------
    def _center(self):
        return QPointF(self.width() / 2, self.height() / 2)

    def _outer_radius(self):
        return min(self.width(), self.height()) / 2 - 6

    def _knob_radius(self):
        return self._outer_radius() * 0.28

    def _max_travel(self):
        return self._outer_radius() - self._knob_radius() - 4

    # -- valeurs ------------------------------------------------------------
    def position(self):
        travel = self._max_travel()
        if travel <= 0:
            return 0.0, 0.0
        return self._knob.x() / travel, -self._knob.y() / travel

    def magnitude(self):
        x, y = self.position()
        return min(1.0, (x * x + y * y) ** 0.5)

    def center_knob(self):
        self._knob = QPointF(0.0, 0.0)
        self.update()

    # -- rendu --------------------------------------------------------------
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = self._center()
        outer = self._outer_radius()

        enabled = self.isEnabled()
        p.setPen(QPen(QColor(RING if enabled else RING_OFF), 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(c, outer, outer)

        kr = self._knob_radius()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(GREEN) if enabled else QColor(GREEN_DIM))
        p.drawEllipse(c + self._knob, kr, kr)

    # -- interaction --------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._dragging = True
        self._update_knob(event.position())

    def mouseMoveEvent(self, event):
        if self._dragging:
            self._update_knob(event.position())

    def mouseReleaseEvent(self, event):
        if not self._dragging:
            return
        self._dragging = False
        self.center_knob()
        self.moved.emit(0.0, 0.0)
        self.released.emit()

    def _update_knob(self, pos):
        delta = pos - self._center()
        travel = self._max_travel()
        norm = (delta.x() ** 2 + delta.y() ** 2) ** 0.5
        if norm > travel and norm > 0:
            delta = delta * (travel / norm)
        self._knob = delta
        self.update()
        x, y = self.position()
        self.moved.emit(x, y)


class StatusLed(QWidget):
    """Petite LED d'etat."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._on = False
        self.setFixedSize(12, 12)

    def set_on(self, state):
        self._on = bool(state)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(GREEN if self._on else RED))
        p.drawEllipse(self.rect().adjusted(2, 2, -2, -2))


class VideoView(QLabel):
    """Zone d'affichage du flux video (placeholder tant qu'aucune image n'arrive)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(320, 180)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._has_frame = False
        self._show_placeholder()

    def _show_placeholder(self):
        self.setText(
            f'<div style="text-align:center">'
            f'<span style="font-size:34px;font-weight:600;color:{VIDEO_FG}">CAM</span><br>'
            f'<span style="font-size:12px;letter-spacing:2px;color:{VIDEO_FG_DIM}">FLUX VIDEO</span>'
            f'</div>'
        )

    def refresh_theme(self):
        if not self._has_frame:
            self._show_placeholder()

    def show_frame(self, image):
        """TODO : appeler avec une QImage/QPixmap depuis ta boucle d'acquisition."""
        if isinstance(image, QImage):
            image = QPixmap.fromImage(image)
        self._has_frame = True
        self.setPixmap(
            image.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def clear_frame(self):
        self._has_frame = False
        self.setPixmap(QPixmap())
        self._show_placeholder()


class Card(QFrame):
    """Panneau arrondi avec titre centre optionnel."""

    def __init__(self, title=None, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self._vbox = QVBoxLayout(self)
        self._vbox.setContentsMargins(14, 12, 14, 14)
        self._vbox.setSpacing(10)
        self.title_label = None
        self.apply_shadow()
        if title is not None:
            self.title_label = QLabel(title)
            self.title_label.setObjectName("cardTitle")
            self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._vbox.addWidget(self.title_label)

    def apply_shadow(self):
        """Ombre douce en theme clair, aucune en theme sombre."""
        if SHADOW:
            effect = QGraphicsDropShadowEffect(self)
            effect.setBlurRadius(18)
            effect.setOffset(0, 2)
            effect.setColor(QColor(SHADOW))
            self.setGraphicsEffect(effect)
        else:
            self.setGraphicsEffect(None)

    def body(self):
        return self._vbox


# ---------------------------------------------------------------------------
# Fenetre principale
# ---------------------------------------------------------------------------
class RobotControlCenter(QWidget):

    MODES = ["Mode 1 : Joystick", "Mode 2 : Bras"]

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self.setWindowTitle("Robot Control Center v6.0")
        self.resize(1200, 700)
        self.setMinimumSize(980, 620)

        self._mode = 0
        self._powered = False
        self._log_entries = []

        self._build_ui()
        self._connect_signals()
        self._apply_state()
        self.log("Systeme pret.")

    # -- construction -------------------------------------------------------
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 12)
        root.setSpacing(10)

        root.addLayout(self._build_header(), 0)
        root.addLayout(self._build_middle(), 5)
        root.addLayout(self._build_bottom(), 6)

    def _build_header(self):
        row = QHBoxLayout()
        row.setSpacing(10)

        header = Card()
        header.setFixedHeight(94)
        header.body().setContentsMargins(16, 10, 16, 10)
        header.body().setSpacing(0)
        h = QHBoxLayout()
        h.setSpacing(24)

        left = QVBoxLayout()
        left.setSpacing(6)
        title = QLabel("ROBOT CONTROL")
        title.setObjectName("appTitle")
        self.mode_button = QPushButton(self.MODES[self._mode])
        self.mode_button.setObjectName("mode")
        self.mode_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mode_button.setFixedWidth(205)
        left.addWidget(title)
        left.addWidget(self.mode_button)

        power = QHBoxLayout()
        power.setSpacing(10)
        self.power_switch = ToggleSwitch()
        power_label = QLabel("ALIMENTATION")
        power_label.setObjectName("switchLabel")
        power.addWidget(self.power_switch)
        power.addWidget(power_label)

        self.theme_button = QPushButton(self._theme_label())
        self.theme_button.setObjectName("mode")
        self.theme_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_button.setFixedWidth(150)

        h.addLayout(left)
        h.addSpacing(10)
        h.addLayout(power)
        h.addStretch(1)
        h.addWidget(self.theme_button, 0, Qt.AlignmentFlag.AlignVCenter)
        header.body().addLayout(h)

        console_card = Card()
        console_card.setFixedHeight(94)
        console_card.body().setContentsMargins(8, 8, 8, 8)
        self.console = QPlainTextEdit()
        self.console.setObjectName("console")
        self.console.setReadOnly(True)
        self.console.setFrameShape(QFrame.Shape.NoFrame)
        self.console.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        console_card.body().addWidget(self.console)

        row.addWidget(header, 64)
        row.addWidget(console_card, 36)
        return row

    def _build_middle(self):
        row = QHBoxLayout()
        row.setSpacing(10)

        video_card = QFrame()
        video_card.setObjectName("videoCard")
        v = QVBoxLayout(video_card)
        v.setContentsMargins(2, 2, 2, 2)
        self.video = VideoView()
        v.addWidget(self.video)

        speed_card = Card("VITESSE")
        self.gauge = CircularGauge("Vitesse")
        speed_card.body().addWidget(self.gauge, 1)

        speed_row = QHBoxLayout()
        speed_row.setSpacing(10)
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(0, 100)
        self.speed_slider.setValue(0)
        self.power_led = StatusLed()
        speed_row.addWidget(self.speed_slider, 1)
        speed_row.addWidget(self.power_led, 0)
        speed_card.body().addLayout(speed_row)

        row.addWidget(video_card, 64)
        row.addWidget(speed_card, 36)
        return row

    def _build_bottom(self):
        row = QHBoxLayout()
        row.setSpacing(10)

        pilot_card = Card("PILOTAGE")
        pilot = QHBoxLayout()
        pilot.setSpacing(20)
        self.joystick = Joystick()
        self.estop_button = QPushButton("ARRET\nD'URGENCE")
        self.estop_button.setObjectName("estop")
        self.estop_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.estop_button.setFixedSize(142, 120)
        pilot.addSpacing(18)
        pilot.addWidget(self.joystick, 3)
        pilot.addStretch(1)
        pilot.addWidget(self.estop_button, 0, Qt.AlignmentFlag.AlignVCenter)
        pilot.addStretch(2)
        pilot_card.body().addLayout(pilot, 1)

        self.arm_card = Card(f"BRAS ({self.MODES[self._mode].split(' :')[0]})")
        grid = QGridLayout()
        grid.setSpacing(14)
        grid.setContentsMargins(90, 4, 90, 4)
        self.arm_buttons = {}
        for i, (key, text) in enumerate(
            [("up", "Monter"), ("down", "Descendre"),
             ("close", "Fermer"), ("open", "Ouvrir")]
        ):
            btn = QPushButton(text)
            btn.setObjectName("arm")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(88)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            grid.addWidget(btn, i // 2, i % 2)
            self.arm_buttons[key] = btn
        self.arm_card.body().addLayout(grid, 1)

        row.addWidget(pilot_card, 50)
        row.addWidget(self.arm_card, 50)
        return row

    # -- signaux ------------------------------------------------------------
    def _connect_signals(self):
        self.power_switch.toggled.connect(self._on_power)
        self.mode_button.clicked.connect(self._toggle_mode)
        self.theme_button.clicked.connect(self._toggle_theme)
        self.estop_button.clicked.connect(self._on_estop)
        self.joystick.moved.connect(self._on_joystick)
        self.speed_slider.valueChanged.connect(self._on_speed_setpoint)
        for key, btn in self.arm_buttons.items():
            btn.clicked.connect(lambda _=False, k=key: self._on_arm(k))

    # -- theme --------------------------------------------------------------
    @staticmethod
    def _theme_label():
        return "Theme : Clair" if THEME == "light" else "Theme : Sombre"

    def _toggle_theme(self):
        apply_theme("dark" if THEME == "light" else "light")
        self.theme_button.setText(self._theme_label())
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(build_stylesheet())
        for card in self.findChildren(Card):
            card.apply_shadow()
        self.video.refresh_theme()
        self._rebuild_console()
        for widget in (self.gauge, self.joystick,
                       self.power_switch, self.power_led):
            widget.update()

    # -- logique ------------------------------------------------------------
    @staticmethod
    def _log_color(role):
        return {"ok": GREEN, "alert": RED, "dim": TEXT_DIM}.get(role, CONSOLE_FG)

    def _format_log(self, stamp, message, role):
        return (f'<span style="font-family:{MONO};font-size:12px;'
                f'color:{self._log_color(role)}">[{stamp}] {message}</span>')

    def log(self, message, role="info"):
        """role : info | ok | alert | dim"""
        stamp = datetime.now().strftime("%H:%M:%S")
        self._log_entries.append((stamp, message, role))
        self.console.appendHtml(self._format_log(stamp, message, role))
        self.console.verticalScrollBar().setValue(
            self.console.verticalScrollBar().maximum()
        )

    def _rebuild_console(self):
        """Rejoue le journal avec les couleurs du theme courant."""
        self.console.clear()
        for entry in self._log_entries:
            self.console.appendHtml(self._format_log(*entry))

    def _apply_state(self):
        """Met a jour l'activation des controles selon alimentation + mode."""
        joystick_mode = (self._mode == 0)
        self.joystick.setEnabled(self._powered and joystick_mode)
        self.speed_slider.setEnabled(self._powered)
        for btn in self.arm_buttons.values():
            btn.setEnabled(self._powered and not joystick_mode)
        self.power_led.set_on(self._powered)
        self.arm_card.title_label.setText(f"BRAS (Mode {self._mode + 1})")
        self.mode_button.setText(self.MODES[self._mode])
        self._refresh_speed()

    def _refresh_speed(self):
        """La jauge suit directement la consigne du slider."""
        self.gauge.setValue(self.speed_slider.value() if self._powered else 0)

    # -- callbacks (a brancher sur le robot) --------------------------------
    def _on_power(self, state):
        self._powered = bool(state)
        if not self._powered:
            self.joystick.center_knob()
        self._apply_state()
        self.log(
            "Alimentation ACTIVEE." if self._powered else "Alimentation coupee.",
            "ok" if self._powered else "dim",
        )
        # TODO : commander la puissance du robot ici

    def _toggle_mode(self):
        self._mode = (self._mode + 1) % len(self.MODES)
        self.joystick.center_knob()
        self._apply_state()
        self.log(f"Bascule sur {self.MODES[self._mode]}.")

    def _on_estop(self):
        self.power_switch.setChecked(False)
        self._powered = False
        self.joystick.center_knob()
        self.speed_slider.setValue(0)
        self._apply_state()
        self.log("ARRET D'URGENCE declenche.", "alert")
        # TODO : envoyer la trame d'arret d'urgence ici

    def _on_joystick(self, x, y):
        # Pour que la jauge suive aussi l'amplitude du manche, decommenter :
        #   self.gauge.setValue(self.speed_slider.value() * self.joystick.magnitude())
        pass
        # TODO : convertir (x, y) en consignes moteurs et les envoyer

    def _on_speed_setpoint(self, value):
        self._refresh_speed()
        # TODO : transmettre la consigne de vitesse max

    def _on_arm(self, action):
        labels = {"up": "Monter", "down": "Descendre",
                  "close": "Fermer", "open": "Ouvrir"}
        self.log(f"Bras : {labels[action]}.")
        # TODO : commander l'axe du bras correspondant


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(build_stylesheet())
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    window = RobotControlCenter()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
