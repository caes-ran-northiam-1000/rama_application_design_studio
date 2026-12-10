"""PySide6 main-window and form controls."""
from __future__ import annotations

import re
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QSettings, QPropertyAnimation, QEasingCurve, QDate, QPoint
from PySide6.QtGui import QAction, QKeySequence, QPalette, QColor
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDateEdit, QDialog, QFormLayout,
                              QFrame, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QLineEdit,
                              QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton,
                              QScrollArea, QSpinBox, QToolButton, QVBoxLayout, QWidget, QFileDialog,
                              QSplitter, QSizePolicy, QTextBrowser)
from ..config import APP_NAME, PROJECTS_DIR, EXPORTS_DIR
from ..schema import SECTIONS
from ..services.brief_export import build_brief
from ..models import ProjectDocument
from ..services.project_store import load_project, save_project as persist_project
from ..utils import safe_filename
from ..recommendations import OPTION_EXPLANATIONS

MOBILE_PLATFORM_OPTIONS = {"iOS", "iPadOS", "Android", "Android tablet", "watchOS", "Wear OS"}
DESKTOP_PLATFORM_OPTIONS = {"macOS", "Windows", "Linux", "ChromeOS"}
MOBILE_SURFACE_OPTIONS = {"Native mobile app", "Cross-platform mobile app"}
DESKTOP_SURFACE_OPTIONS = {"Native desktop app", "Cross-platform desktop app", "Browser extension", "CLI"}
MOBILE_DEPLOYMENT_OPTIONS = {"Apple App Store", "Google Play", "Enterprise MDM"}
DESKTOP_DEPLOYMENT_OPTIONS = {"Desktop direct distribution", "Microsoft Store", "Mac App Store", "Enterprise MDM"}
MOBILE_ONLY_CLIENT_OPTIONS = {"Swift / UIKit", "Kotlin / Jetpack Compose",
                             "Kotlin / Android Views", "React Native", "Expo"}
DESKTOP_ONLY_CLIENT_OPTIONS = {"Electron", "Tauri", "Qt / PySide6"}

LIGHT_STYLE = """
QMainWindow, QWidget#page { background: #f7f7f7; color: #202020; }
QDialog { background:#f7f7f7; color:#202020; border:1px solid #e5e5e5; border-radius:18px; }
QWidget { font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Helvetica Neue', sans-serif; font-size: 14px; }
QFrame#topbar { background: #f4f4f4; border-bottom: 1px solid #e5e5e5; }
QLabel#appTitle { color: #202020; font-size: 18px; font-weight: 700; }
QLabel#subtitle { color: #626262; font-size: 12px; }
QLabel#sectionNo { color: #2563eb; font-size: 11px; font-weight: 700; }
QLabel#sectionTitle { color: #202020; font-size: 17px; font-weight: 700; }
QLabel#sectionDesc { color: #626262; font-size: 12px; }
QFrame.sectionCard { background: #ffffff; border: 1px solid #e5e5e5; border-radius: 22px; }
QFrame#hero { background: #ffffff; border: 1px solid #e5e5e5; border-radius: 24px; }
QTextBrowser#exportPreview { background:#ffffff; border:1px solid #e5e5e5; border-radius:16px; padding:24px; }
QLabel#heroEyebrow { color: #2563eb; font-size: 11px; font-weight: 700; letter-spacing: 1px; }
QLabel#heroTitle { color: #202020; font-size: 28px; font-weight: 700; }
QLabel#heroBody { color: #626262; font-size: 13px; }
QLabel.fieldLabel { color: #202020; font-weight: 600; }
QLabel.fieldHelp { color: #858585; font-size: 11px; }
QLineEdit, QComboBox, QPlainTextEdit, QDateEdit, QSpinBox { color:#202020; background: #eaeaea; border: 1px solid #e5e5e5; border-radius: 12px; padding: 11px 13px; min-height: 22px; selection-background-color: #b8cef4; }
QLineEdit:hover, QComboBox:hover, QDateEdit:hover, QSpinBox:hover { border-color:#d0d0d0; }
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QDateEdit:focus, QSpinBox:focus { border: 1px solid #2563eb; background: #ffffff; }
QComboBox::drop-down { border: none; width: 30px; }
QCheckBox { spacing: 10px; color: #383838; padding: 6px 3px; }
QCheckBox::indicator { width: 18px; height: 18px; border-radius: 6px; }
QPushButton { background: #f3f3f3; color: #202020; border: 1px solid #e5e5e5; border-radius: 12px; padding: 11px 17px; font-weight: 600; min-height: 20px; }
QPushButton:hover { background: #e5e5e5; border-color: #d8d8d8; }
QPushButton:pressed { background: #d8d8d8; }
QPushButton:disabled { color: #a5a5a5; background:#f0f0f0; }
QPushButton#primary { background: #2563eb; color: #fff; border: 1px solid #2563eb; }
QPushButton#primary:hover { background: #1d55cc; }
QPushButton#primary:pressed { background: #1746aa; }
QPushButton#quiet { background: transparent; border-color: transparent; color: #626262; }
QScrollArea { border: none; background: transparent; }
QStatusBar { background: #f4f4f4; color: #626262; border-top: 1px solid #e5e5e5; }
QSplitter::handle { height: 8px; }
QListWidget#sectionNav { background: transparent; border: none; outline: none; padding: 8px; }
QListWidget#sectionNav::item { color:#626262; border-radius:12px; padding:12px 10px; margin:3px 0; }
QListWidget#sectionNav::item:hover { background:#e5e5e5; }
QListWidget#sectionNav::item:selected { background:#e8effb; color:#1f56b5; font-weight:650; }
QFrame#sidebar { background:#f0f0f0; border-right:1px solid #e5e5e5; }
QProgressBar { border:0; background:#e2e2e2; border-radius:3px; height:6px; text-align:center; }
QProgressBar::chunk { background:#2563eb; border-radius:3px; }
QToolTip { background:#252832; color:#fff; border:1px solid #343846; padding:8px 10px; border-radius:7px; }
QToolButton { background:#f3f3f3; color:#202020; border:1px solid #e5e5e5; border-radius:10px; min-width:32px; min-height:32px; padding:3px; }
QToolButton:hover { background:#e5e5e5; }
QToolButton:pressed { background:#d8d8d8; }
QLabel#sideEyebrow { color:#626262; font-size:11px; font-weight:700; letter-spacing:0.7px; }
QLabel#coverageLabel { color:#626262; font-size:11px; }
QLabel#draftStatus { color:#626262; font-size:11px; padding:8px 4px; }
QLabel#smartHint { color:#626262; font-size:13px; background:#f3f3f3; border-radius:12px; padding:12px 14px; }
QLabel#recommendationBadge { color:#1f56b5; background:#e8effb; border-radius:7px; padding:3px 7px; font-size:9px; font-weight:700; }
QLineEdit#globalSearch { background:#eaeaea; border-radius:10px; min-height:20px; }
QComboBox QAbstractItemView { background:#ffffff; color:#202020; selection-background-color:#e8effb; border:1px solid #e5e5e5; border-radius:12px; padding:7px; outline:0; }
QComboBox QAbstractItemView::item { min-height:30px; padding:6px 10px; border-radius:8px; }
QListWidget { background:#ffffff; color:#202020; border:0; border-radius:12px; outline:0; padding:4px; }
QListWidget::item { min-height:34px; padding:7px 10px; border-radius:9px; }
QListWidget::item:hover { background:#f0f0f0; }
QListWidget::item:selected { background:#e8effb; color:#1f56b5; }
QMenu { background:#ffffff; color:#202020; border:1px solid #e5e5e5; border-radius:14px; padding:7px; }
QMenu::item { padding:9px 26px; border-radius:9px; }
QMenu::item:selected { background:#e8effb; color:#1f56b5; }
QScrollBar:vertical { background:transparent; width:10px; margin:2px; }
QScrollBar::handle:vertical { background:#d8d8d8; min-height:28px; border-radius:4px; }
QScrollBar::handle:vertical:hover { background:#bdbdbd; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
"""

_DARK_TOKENS = {
    "rgba(255,255,255,0.96)": "#252525",
    "#f7f7f7": "#171717", "#f4f4f4": "#252525", "#f0f0f0": "#202020",
    "#ffffff": "#292929", "#fff": "#292929", "#f3f3f3": "#303030",
    "#eaeaea": "#363636", "#e5e5e5": "#353535", "#e2e2e2": "#303030",
    "#e8effb": "#303a4a", "#d8d8d8": "#414141", "#202020": "#f2f2f2",
    "#626262": "#a1a1a1", "#858585": "#858585", "#a5a5a5": "#707070",
    "#2563eb": "#5b8def", "#1d55cc": "#76a0f2", "#1746aa": "#8baff5",
    "#1f56b5": "#9bb8f5", "#383838": "#e1e1e1", "#bdbdbd": "#555555",
}
DARK_STYLE = LIGHT_STYLE
for _index, (_light, _dark) in enumerate(_DARK_TOKENS.items()):
    DARK_STYLE = DARK_STYLE.replace(_light, f"@@DARK_{_index}@@")
for _index, _dark in enumerate(_DARK_TOKENS.values()):
    DARK_STYLE = DARK_STYLE.replace(f"@@DARK_{_index}@@", _dark)
DARK_STYLE += """
QDialog { background:#171717; color:#f2f2f2; border-color:#353535; }
QTextBrowser#exportPreview { background:#292929; border-color:#353535; }
QToolButton { background:#303030; border-color:#353535; color:#f2f2f2; }
QToolButton:hover { background:#414141; }
QToolButton:pressed { background:#4a4a4a; }
QPushButton#primary { color:#f2f2f2; background:#4779cf; border-color:#4779cf; }
QPushButton#primary:hover { background:#5b8def; border-color:#5b8def; }
QPushButton#primary:pressed { background:#3566b7; }
QPushButton:hover, QToolButton:hover { background:#414141; }
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus { background:#363636; border:1px solid #5b8def; }
QLineEdit:hover, QComboBox:hover, QDateEdit:hover, QSpinBox:hover { border-color:#555555; }
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QDateEdit:focus, QSpinBox:focus { background:#363636; border:1px solid #5b8def; }
QListWidget#sectionNav::item:hover { background:#414141; }
QListWidget#sectionNav::item:selected { background:#303a4a; color:#9bb8f5; }
QProgressBar { background:#353535; }
QProgressBar::chunk { background:#5b8def; }
QFrame#sidebar { background:#202020; border-right:1px solid #353535; }
QFrame#topbar { background:#252525; border-bottom:1px solid #353535; }
QComboBox QAbstractItemView, QMenu { background:#292929; color:#f2f2f2; border:1px solid #353535; }
QListWidget { background:#292929; color:#f2f2f2; }
QListWidget::item:hover { background:#414141; }
QListWidget::item:selected { background:#303a4a; color:#9bb8f5; }
QMenu::item:selected, QComboBox QAbstractItemView::item:selected { background:#303a4a; color:#9bb8f5; }
QScrollBar::handle:vertical { background:#414141; }
QScrollBar::handle:vertical:hover { background:#555555; }
QLabel#smartHint { color:#a1a1a1; background:#252525; }
QLabel#recommendationBadge { color:#a9c5ff; background:#303a4a; }
"""

ADVANCED_KEYS = {
    "guardrail_metrics", "research", "technical_unknowns", "decisions", "data_sources",
    "data_quality", "data_residency", "retention", "accessibility_notes", "locale_behavior",
    "sessions", "sensitivity", "compliance", "incident", "integration_contracts",
    "ai_evaluation", "location", "performance_targets", "availability",
    "reliability", "observability", "scaling", "operations", "test_matrix", "rollout",
    "operations_delivery", "documentation", "dependencies", "timeline", "budget", "risks",
    "governance", "vendors",
}


class CheckableComboBox(QComboBox):
    """Searchable, multi-select combo that keeps its menu open while choosing."""
    from PySide6.QtCore import Signal
    selectionChanged = Signal()

    def __init__(self, options: list[str], parent: QWidget | None = None):
        super().__init__(parent)
        from PySide6.QtCore import QSortFilterProxyModel
        from PySide6.QtGui import QStandardItem, QStandardItemModel
        from PySide6.QtWidgets import QListView

        self.source_model = QStandardItemModel(self)
        for option in options:
            item = QStandardItem(option)
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable |
                          Qt.ItemFlag.ItemIsUserCheckable)
            item.setData(Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
            item.setToolTip(OPTION_EXPLANATIONS.get(
                option, f"Select this option if it is in scope. Review whether it fits your users, "
                f"platforms and constraints.\n\n{option}"))
            self.source_model.appendRow(item)
        self.filter_model = QSortFilterProxyModel(self)
        self.filter_model.setSourceModel(self.source_model)
        self.filter_model.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.filter_model.setFilterKeyColumn(0)
        self.setModel(self.filter_model)
        self.setView(QListView(self))
        self.view().pressed.connect(self._toggle_item)
        self.activated.connect(lambda _index: QTimer.singleShot(0, self._restore_summary))
        self.setEditable(True)
        self.lineEdit().setReadOnly(True)
        self.lineEdit().setPlaceholderText("Choose one or more…")
        self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.setMaxVisibleItems(12)
        self.setMinimumContentsLength(20)
        self._summary = "Choose one or more…"
        self._restore_summary()

    def _toggle_item(self, proxy_index):
        source_index = self.filter_model.mapToSource(proxy_index)
        item = self.source_model.itemFromIndex(source_index)
        state = item.data(Qt.ItemDataRole.CheckStateRole)
        item.setData(Qt.CheckState.Unchecked if state == Qt.CheckState.Checked
                     else Qt.CheckState.Checked, Qt.ItemDataRole.CheckStateRole)
        self._restore_summary()
        self.selectionChanged.emit()
        QTimer.singleShot(0, self.showPopup)

    def _restore_summary(self):
        selected = []
        for i in range(self.source_model.rowCount()):
            item = self.source_model.item(i)
            if item.data(Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked:
                selected.append(item.text() if item.isEnabled() else f"{item.text()} (unavailable)")
        self._summary = ", ".join(selected) if selected else "Choose one or more…"
        self.lineEdit().setText(self._summary)

    def set_filter(self, text: str):
        self.filter_model.setFilterFixedString(text.strip())

    def selected_values(self, include_disabled: bool = True) -> list[str]:
        return [self.source_model.item(i).text()
                for i in range(self.source_model.rowCount())
                if self.source_model.item(i).data(Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked
                and (include_disabled or self.source_model.item(i).isEnabled())]

    def option_names(self) -> list[str]:
        return [self.source_model.item(i).text() for i in range(self.source_model.rowCount())]

    def set_option_enabled(self, option: str, enabled: bool, explanation: str = ""):
        for i in range(self.source_model.rowCount()):
            item = self.source_model.item(i)
            if item.text() == option:
                item.setEnabled(enabled)
                item.setToolTip(explanation if not enabled else
                                f"Select this option if it is in scope.\n\n{option}")
                break
        self._restore_summary()

    def set_selected(self, values: list[str]):
        selected = set(values or [])
        for i in range(self.source_model.rowCount()):
            item = self.source_model.item(i)
            item.setData(Qt.CheckState.Checked if item.text() in selected else Qt.CheckState.Unchecked,
                         Qt.ItemDataRole.CheckStateRole)
        self._restore_summary()

    def showPopup(self):
        popup = MultiSelectPopup(self)
        self._selection_popup = popup
        _place_popup(popup, self, 500, 470)
        popup.exec()
        self._restore_summary()


def _place_popup(popup: QDialog, anchor: QWidget, width: int, height: int):
    origin = anchor.mapToGlobal(QPoint(0, anchor.height()))
    screen = QApplication.screenAt(origin) or QApplication.primaryScreen()
    zoom = getattr(anchor.window(), "zoom_percent", 100) / 100
    width = max(anchor.width(), round(width * zoom))
    height = round(height * zoom)
    if screen:
        area = screen.availableGeometry()
        width = min(width, area.width() - 24)
        height = min(height, area.height() - 24)
    popup.setFixedSize(width, height)
    if screen:
        x = min(max(area.left() + 12, origin.x()), area.right() - popup.width() - 12)
        y = origin.y()
        if y + popup.height() > area.bottom() - 12:
            y = anchor.mapToGlobal(QPoint(0, 0)).y() - popup.height()
        y = min(max(area.top() + 12, y), area.bottom() - popup.height() - 12)
        popup.move(x, y)
    popup.show()


class MultiSelectPopup(QDialog):
    def __init__(self, combo: CheckableComboBox):
        super().__init__(combo.window(), Qt.WindowType.Popup)
        self.combo = combo
        self.setWindowTitle("Choose options")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 17, 18, 16)
        layout.setSpacing(11)
        title = QLabel("Choose one or more")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search options…")
        self.search.setClearButtonEnabled(True)
        layout.addWidget(self.search)
        self.list = QListWidget()
        self.list.setSpacing(3)
        self.list.setToolTip("Select multiple choices. Disabled items are preserved but do not apply to this product type.")
        self._items = []
        self._selected = set(combo.selected_values(include_disabled=True))
        for index in range(combo.source_model.rowCount()):
            source = combo.source_model.item(index)
            selected = source.text() in self._selected
            item = QListWidgetItem(("✓   " if selected else "○   ") + source.text())
            item.setToolTip(source.toolTip())
            item.setFlags((Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                          if source.isEnabled() else Qt.ItemFlag.ItemIsSelectable)
            if not source.isEnabled():
                item.setText(("✓   " if selected else "○   ") + source.text() + "  ·  unavailable")
            item.setData(Qt.ItemDataRole.UserRole, source.text())
            item.setData(Qt.ItemDataRole.UserRole + 1, selected)
            self.list.addItem(item)
            self._items.append(item)
        self.list.itemClicked.connect(self._toggle_row)
        self.search.textChanged.connect(self._filter)
        layout.addWidget(self.list, 1)
        footer = QHBoxLayout()
        clear = QPushButton("Clear")
        clear.setToolTip("Remove all available selections. Unavailable values stay preserved in the project.")
        clear.clicked.connect(self._clear)
        footer.addWidget(clear)
        footer.addStretch(1)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        footer.addWidget(cancel)
        done = QPushButton("Done")
        done.setObjectName("primary")
        done.clicked.connect(self._commit)
        footer.addWidget(done)
        layout.addLayout(footer)

    def _toggle_row(self, item):
        option = item.data(Qt.ItemDataRole.UserRole)
        source = next((self.combo.source_model.item(i) for i in range(self.combo.source_model.rowCount())
                       if self.combo.source_model.item(i).text() == option), None)
        if source and source.isEnabled():
            selected = not item.data(Qt.ItemDataRole.UserRole + 1)
            item.setData(Qt.ItemDataRole.UserRole + 1, selected)
            item.setText(("✓   " if selected else "○   ") + option)
            if selected:
                self._selected.add(option)
            else:
                self._selected.discard(option)

    def _filter(self, text: str):
        query = text.strip().casefold()
        for item in self._items:
            item.setHidden(query not in item.data(Qt.ItemDataRole.UserRole).casefold())

    def _clear(self):
        unavailable = {self.combo.source_model.item(i).text()
                       for i in range(self.combo.source_model.rowCount())
                       if not self.combo.source_model.item(i).isEnabled()}
        self._selected.intersection_update(unavailable)
        for item in self._items:
            option = item.data(Qt.ItemDataRole.UserRole)
            selected = option in self._selected
            item.setData(Qt.ItemDataRole.UserRole + 1, selected)
            unavailable_label = "  ·  unavailable" if not item.flags() & Qt.ItemFlag.ItemIsEnabled else ""
            item.setText(("✓   " if selected else "○   ") + option + unavailable_label)

    def _commit(self):
        self.combo.set_selected(list(self._selected))
        self.combo.selectionChanged.emit()
        self.accept()


class SearchPickerComboBox(QComboBox):
    """A roomy, searchable popover for single-choice fields."""

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(min(hint.width(), 190))
        return hint

    def showPopup(self):
        popup = SingleSelectPopup(self)
        self._selection_popup = popup
        _place_popup(popup, self, 480, 500)
        popup.exec()


class SingleSelectPopup(QDialog):
    def __init__(self, combo: SearchPickerComboBox):
        super().__init__(combo.window(), Qt.WindowType.Popup)
        self.combo = combo
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 17, 18, 16)
        layout.setSpacing(11)
        title = QLabel("Choose an option")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search options…")
        self.search.setClearButtonEnabled(True)
        layout.addWidget(self.search)
        self.list = QListWidget()
        self.list.setSpacing(3)
        current_index = combo.currentIndex()
        for index in range(combo.count()):
            option = combo.itemText(index)
            item = QListWidgetItem(option)
            item.setToolTip(combo.itemData(index, Qt.ItemDataRole.ToolTipRole) or
                            f"Choose {option} if it fits this product's needs and constraints.")
            model_item = combo.model().item(index) if hasattr(combo.model(), "item") else None
            if model_item and not model_item.isEnabled():
                item.setFlags(Qt.ItemFlag.ItemIsSelectable)
                item.setText(f"{option}  ·  unavailable")
                item.setToolTip(model_item.toolTip())
            item.setData(Qt.ItemDataRole.UserRole, index)
            self.list.addItem(item)
            if index == current_index:
                self.list.setCurrentItem(item)
        self.list.itemClicked.connect(self._choose)
        self.list.itemActivated.connect(self._choose)
        self.search.textChanged.connect(self._filter)
        layout.addWidget(self.list, 1)
        footer = QHBoxLayout()
        footer.addStretch(1)
        if combo.findText("Other / Custom") >= 0:
            custom = QPushButton("Use a custom value…")
            custom.clicked.connect(self._custom)
            footer.addWidget(custom)
        close = QPushButton("Close")
        close.clicked.connect(self.reject)
        footer.addWidget(close)
        layout.addLayout(footer)
        self.search.setFocus(Qt.FocusReason.PopupFocusReason)

    def _choose(self, item: QListWidgetItem):
        index = item.data(Qt.ItemDataRole.UserRole)
        model_item = self.combo.model().item(index) if hasattr(self.combo.model(), "item") else None
        if model_item and not model_item.isEnabled():
            return
        self.combo.setCurrentIndex(index)
        self.accept()

    def _custom(self):
        self.combo.setCurrentText("Other / Custom")
        self.accept()

    def _filter(self, text: str):
        query = text.strip().casefold()
        for index in range(self.list.count()):
            item = self.list.item(index)
            item.setHidden(query not in self.combo.itemText(item.data(Qt.ItemDataRole.UserRole)).casefold())


class FieldControl(QWidget):
    def __init__(self, spec: dict, parent: QWidget | None = None):
        super().__init__(parent)
        self.spec = spec
        self.control: QWidget
        self._loading = False
        self._recommendation_active = bool(spec.get("recommendation_reason") or spec.get("recommendation"))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 14)
        layout.setSpacing(9)

        label_row = QHBoxLayout()
        label = QLabel(spec["label"])
        label.setProperty("class", "fieldLabel")
        label.setObjectName("fieldLabel")
        label.setToolTip(self._guidance(spec))
        self.setToolTip(self._guidance(spec))
        label_row.addWidget(label)
        label_row.addStretch(1)
        self.recommendation_badge = QLabel("RECOMMENDED")
        self.recommendation_badge.setObjectName("recommendationBadge")
        self.recommendation_badge.setToolTip(
            spec.get("recommendation_reason", "Suggested starting point. Confirm or override for your product."))
        self.recommendation_badge.setVisible(self._recommendation_active)
        if self._recommendation_active:
            label_row.addWidget(self.recommendation_badge)
        layout.addLayout(label_row)

        kind = spec["kind"]
        if kind == "line":
            self.control = QLineEdit()
            self.control.setText(spec["default"])
            self.control.setClearButtonEnabled(True)
            self.control.setPlaceholderText("Add a short, project-specific answer…")
        elif kind == "checks":
            self.control = CheckableComboBox(spec["options"])
            self.control.selectionChanged.connect(self._checks_changed)
            self.recommendation_button = None
            if spec.get("recommendation"):
                self.recommendation_button = QToolButton()
                self.recommendation_button.setText("Use recommended choices")
                self.recommendation_button.setObjectName("quiet")
                self.recommendation_button.setToolTip("Apply these suggested choices as a starting point. They remain marked as recommendations until you change them.")
                self.recommendation_button.clicked.connect(self._apply_recommendation)
                layout.addWidget(self.recommendation_button)
                self.control.set_selected(spec.get("default", []))
                self._recommendation_active = True
                self.recommendation_badge.setVisible(True)
        elif kind == "date":
            self.control = QDateEdit()
            self.control.setCalendarPopup(True)
            self.control.setDisplayFormat("d MMM yyyy")
            self.control.setMinimumDate(QDate(1900, 1, 1))
            self.control.setSpecialValueText("Not set")
            self.control.setDate(QDate(1900, 1, 1))
            self.control.setToolTip("Choose an intended launch date. Leave it as Not set until the date is agreed.")
        elif kind == "number":
            self.control = QSpinBox()
            self.control.setRange(0, 1_000_000_000)
            self.control.setSpecialValueText("Not set")
            self.control.setValue(0)
            self.control.setToolTip("Enter an estimate. Use zero only when that is the actual estimate; otherwise leave Not set.")
        elif kind in ("combo", "guided"):
            self.control = SearchPickerComboBox()
            self.control.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
            options = list(spec["options"])
            if "Other / Custom" not in options:
                options.append("Other / Custom")
            self.control.addItems(options)
            for index, option in enumerate(options):
                explanation = spec.get("recommendation_reason", "")
                if option.startswith("Recommended ·"):
                    explanation = spec.get("recommendation_reason", "Suggested starting point; confirm against your project.")
                elif option == "Other / Custom":
                    explanation = "Choose this to provide a value that is not in the suggested list."
                else:
                    explanation = OPTION_EXPLANATIONS.get(
                        option, f"Choose {option} when it fits your product's users and constraints. "
                        "Consider implementation effort, cost, privacy and long-term maintenance.")
                self.control.setItemData(index, explanation, Qt.ItemDataRole.ToolTipRole)
            self.control.setCurrentText(spec["default"] or "")
            self.control.setToolTip(self._guidance(spec))
            self.control.currentTextChanged.connect(self._choice_changed)

            self.custom_input = QLineEdit()
            self.custom_input.setPlaceholderText("Describe your custom choice…")
            self.custom_input.setClearButtonEnabled(True)
            self.custom_input.setToolTip("Your custom value replaces the Other / Custom placeholder in the generated brief.")
            self.custom_input.setVisible(self.control.currentText() == "Other / Custom")
            layout.addWidget(self.custom_input)

            if kind == "guided":
                self.detail_toggle = QToolButton()
                self.detail_toggle.setText("＋ Add project-specific detail")
                self.detail_toggle.setObjectName("quiet")
                self.detail_toggle.setToolTip("Expand only if the recommendation needs context or a project-specific exception.")
                self.detail = QPlainTextEdit()
                self.detail.setPlaceholderText("Add context, constraints, examples or a reason for choosing another option…")
                self.detail.setMaximumHeight(max(110, min(180, spec["height"] * 20 + 70)))
                self.detail.setToolTip("Optional details are included under the selected recommendation in the exported brief.")
                self.detail.hide()
                self.detail_toggle.clicked.connect(self._toggle_detail)
                layout.addWidget(self.detail_toggle)
                layout.addWidget(self.detail)
        else:
            edit = QPlainTextEdit()
            edit.setPlainText(spec["default"])
            edit.setMinimumHeight(spec["height"] * 24 + 24)
            edit.setMaximumHeight(max(150, spec["height"] * 30 + 36))
            edit.setPlaceholderText("Add specific information. You can write “Not decided yet” and name an owner.")
            self.control = edit

        layout.addWidget(self.control)
        self.control.setToolTip(self._guidance(spec))
        if spec["help"]:
            help_label = QLabel(spec["help"])
            help_label.setProperty("class", "fieldHelp")
            help_label.setWordWrap(True)
            layout.addWidget(help_label)

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(min(hint.width(), 400))
        return hint

    @staticmethod
    def _guidance(spec: dict) -> str:
        reason = spec.get("recommendation_reason", "")
        specific = spec.get("help", "")
        pieces = []
        if reason:
            pieces.append("Why this is recommended: " + reason)
        if specific:
            pieces.append(specific)
        pieces.append(
            f"What to record: {spec['label']}. Choose a starting point, then adapt it to your users, "
            "platform and constraints. If it is unknown, identify who will decide; if irrelevant, say why.")
        return "\n\n".join(pieces)

    def _choice_changed(self, value: str):
        if not self._loading:
            self._recommendation_active = False
            self.recommendation_badge.setVisible(False)
        custom = value == "Other / Custom" or value not in self.spec.get("options", [])
        if hasattr(self, "custom_input"):
            self.custom_input.setVisible(custom)
        if hasattr(self, "detail") and value == "Other / Custom":
            self.detail.show()
            self.detail_toggle.setText("− Hide project-specific detail")

    def _checks_changed(self):
        if self._loading:
            return
        self._recommendation_active = False
        self.recommendation_badge.setVisible(False)
        if "Other / Custom" in self.control.selected_values() and hasattr(self, "_custom"):
            self._custom_button.setText("− Hide custom options")
            self._custom_button.setVisible(True)
            self._custom.show()

    def _apply_recommendation(self):
        self._loading = True
        self.control.set_selected(self.spec["recommendation"])
        self._recommendation_active = True
        self.recommendation_badge.setVisible(True)
        self.control.selectionChanged.emit()
        self._loading = False

    def _toggle_detail(self):
        visible = not self.detail.isVisible()
        self.detail.setVisible(visible)
        self.detail_toggle.setText("− Hide project-specific detail" if visible else "＋ Add project-specific detail")

    def value(self, include_unavailable: bool = True):
        kind = self.spec["kind"]
        if kind == "line":
            return self.control.text().strip()
        if kind == "checks":
            selected = self.control.selected_values(include_disabled=include_unavailable)
            custom = self._custom.toPlainText().strip() if hasattr(self, "_custom") else ""
            if custom:
                selected.extend(line.strip() for line in custom.splitlines() if line.strip())
            return {"selected": selected, "recommended": self._recommendation_active}
        if kind == "date":
            if self.control.date() == self.control.minimumDate():
                return ""
            return self.control.date().toString(Qt.DateFormat.ISODate)
        if kind == "number":
            return "" if self.control.value() == 0 else self.control.value()
        if kind in ("combo", "guided"):
            choice = self.control.currentText().strip()
            custom = self.custom_input.text().strip() if hasattr(self, "custom_input") else ""
            if choice != "Other / Custom" and choice not in self.spec.get("options", []):
                custom, choice = choice, "Other / Custom"
            if kind == "guided":
                return {"choice": choice, "custom": custom,
                        "detail": self.detail.toPlainText().strip(),
                        "recommended": self._recommendation_active}
            if self.spec.get("recommendation_reason"):
                return {"choice": choice, "custom": custom,
                        "recommended": self._recommendation_active}
            if choice == "Other / Custom":
                return {"choice": choice, "custom": custom, "recommended": False}
            return choice
        return self.control.toPlainText().strip()

    def set_value(self, value):
        self._loading = True
        kind = self.spec["kind"]
        if kind == "line":
            self.control.setText(str(value or ""))
        elif kind == "checks":
            if isinstance(value, dict):
                selected = value.get("selected", [])
                self._recommendation_active = bool(value.get("recommended", False))
            else:
                selected = value if isinstance(value, list) else []
                self._recommendation_active = False
            self.control.set_selected(selected)
            if hasattr(self, "_custom"):
                known = set(self.spec["options"])
                custom_values = [x for x in selected if x not in known]
                self._custom.setPlainText("\n".join(custom_values))
                show_custom = bool(custom_values or "Other / Custom" in selected)
                self._custom.setVisible(show_custom)
                self._custom_button.setText("− Hide custom options" if show_custom else "＋ Add custom options")
            self.recommendation_badge.setVisible(self._recommendation_active)
        elif kind == "date":
            date = QDate.fromString(str(value or ""), Qt.DateFormat.ISODate)
            self.control.setDate(date if date.isValid() else self.control.minimumDate())
        elif kind == "number":
            try:
                self.control.setValue(int(value or 0))
            except (TypeError, ValueError):
                self.control.setValue(0)
        elif kind in ("combo", "guided"):
            if isinstance(value, dict):
                choice = value.get("choice", "")
                recommended = bool(value.get("recommended", False))
                custom = value.get("custom", "")
                detail = value.get("detail", "")
            else:
                choice, recommended, custom, detail = str(value or ""), False, "", ""
            if choice not in self.spec.get("options", []) and choice != "Other / Custom":
                custom, choice = choice, "Other / Custom"
            if custom:
                choice = "Other / Custom"
            self.control.setCurrentText(choice)
            if hasattr(self, "custom_input"):
                self.custom_input.setText(custom)
                self.custom_input.setVisible(choice == "Other / Custom")
            if hasattr(self, "detail"):
                self.detail.setPlainText(detail)
                expanded = bool(detail)
                self.detail.setVisible(expanded)
                self.detail_toggle.setText("− Hide project-specific detail" if expanded else "＋ Add project-specific detail")
            self._recommendation_active = recommended
            self.recommendation_badge.setVisible(recommended)
        else:
            self.control.setPlainText(str(value or ""))
        self._loading = False


class SectionCard(QFrame):
    def __init__(self, number: str, title: str, fields: list[dict], app: "Studio"):
        super().__init__()
        self.setProperty("class", "sectionCard")
        self.setObjectName("sectionCard")
        self.setFrameShape(QFrame.NoFrame)
        self.controls: dict[str, FieldControl] = {}
        self.advanced_widgets: list[QWidget] = []
        self.field_widgets: dict[str, list[QWidget]] = {}
        self.section_title = title
        outer = QVBoxLayout(self)
        outer.setContentsMargins(30, 28, 30, 30)
        outer.setSpacing(17)
        heading = QHBoxLayout()
        num = QLabel(number)
        num.setObjectName("sectionNo")
        num.setFixedWidth(28)
        heading.addWidget(num, alignment=Qt.AlignTop)
        titles = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")
        desc = QLabel(app.SECTION_DESCRIPTIONS.get(title, "Define the decisions and requirements for this area."))
        desc.setObjectName("sectionDesc")
        desc.setWordWrap(True)
        titles.addWidget(title_label)
        titles.addWidget(desc)
        heading.addLayout(titles, 1)
        outer.addLayout(heading)
        rule = QFrame()
        rule.setFrameShape(QFrame.HLine)
        rule.setStyleSheet("color:#eef0f3")
        outer.addWidget(rule)
        form = QFormLayout()
        form.setContentsMargins(34, 0, 0, 0)
        form.setVerticalSpacing(12)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        for spec in fields:
            control = FieldControl(spec)
            self.controls[spec["key"]] = control
            self.field_widgets[spec["key"]] = [control]
            if spec["key"] in ADVANCED_KEYS:
                self.advanced_widgets.append(control)
            form.addRow(control)
            if spec["kind"] == "checks":
                add_custom = QToolButton()
                add_custom.setText("＋ Add custom options")
                add_custom.setObjectName("quiet")
                add_custom.setCursor(Qt.PointingHandCursor)
                add_custom.setToolTip("Add any project-specific choices that are missing from the suggested list.")
                custom = QPlainTextEdit()
                custom.setPlaceholderText("Add project-specific options, one per line")
                custom.setMaximumHeight(68)
                custom.setToolTip("Enter one custom option per line. These values are included in the saved project and exported brief.")
                custom.hide()
                control._custom = custom
                control._custom_button = add_custom
                add_custom.clicked.connect(lambda _=False, w=custom, b=add_custom: (w.setVisible(not w.isVisible()), b.setText("− Hide custom options" if w.isVisible() else "＋ Add custom options")))
                form.addRow(add_custom)
                form.addRow(custom)
                self.field_widgets[spec["key"]].extend([add_custom, custom])
                if spec["key"] in ADVANCED_KEYS:
                    self.advanced_widgets.extend([add_custom, custom])
        outer.addLayout(form)

    def set_advanced_visible(self, visible: bool):
        for widget in self.advanced_widgets:
            widget.setVisible(visible)

    def set_field_visible(self, key: str, visible: bool):
        for widget in self.field_widgets.get(key, []):
            widget.setVisible(visible)


class BriefPreviewDialog(QDialog):
    """Rendered, review-first preview shown only when exporting a brief."""

    def __init__(self, markdown: str, save_action, parent=None):
        super().__init__(parent)
        self.markdown = markdown
        self.save_action = save_action
        self.setWindowTitle("Review your design brief")
        self.setMinimumSize(760, 580)
        self.resize(1020, 780)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(14)
        title = QLabel("Review your brief")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        description = QLabel(
            "Check the generated document before saving. Suggested starting points are marked for confirmation.")
        description.setObjectName("sectionDesc")
        description.setWordWrap(True)
        layout.addWidget(description)
        self.document_view = QTextBrowser()
        self.document_view.setObjectName("exportPreview")
        self.document_view.setOpenExternalLinks(False)
        self.document_view.setMarkdown(markdown)
        self.document_view.setToolTip("This is the rendered Markdown brief. Use Copy Markdown to copy the source text.")
        layout.addWidget(self.document_view, 1)
        footer = QHBoxLayout()
        self.copy_button = QPushButton("Copy Markdown")
        self.copy_button.setToolTip("Copy the complete Markdown brief to the clipboard.")
        self.copy_button.clicked.connect(self.copy_markdown)
        footer.addWidget(self.copy_button)
        footer.addStretch(1)
        self.save_button = QPushButton("Save Markdown…")
        self.save_button.setObjectName("primary")
        self.save_button.setToolTip("Choose where to save this reviewed brief as a Markdown file.")
        self.save_button.clicked.connect(self.save_markdown)
        footer.addWidget(self.save_button)
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.reject)
        footer.addWidget(close_button)
        layout.addLayout(footer)

    def copy_markdown(self):
        QApplication.clipboard().setText(self.markdown)
        self.copy_button.setText("Copied")
        QTimer.singleShot(1400, lambda: self.copy_button.setText("Copy Markdown"))

    def save_markdown(self):
        if self.save_action():
            self.accept()


class Studio(QMainWindow):
    SECTION_DESCRIPTIONS = {
        "Product definition": "Establish the product intent, decision ownership and boundaries.",
        "Users & evidence": "Ground the work in identifiable users, observed needs and measurable outcomes.",
        "Scope & requirements": "Separate priority levels; write requirements and acceptance criteria that can be verified.",
        "Platform & architecture": "Record target surfaces, support policy, technical boundaries and material decisions.",
        "Information & data": "Specify data ownership, lifecycle, sensitivity, synchronization and portability.",
        "Experience & visual design": "Define information architecture, interaction behavior and visual direction.",
        "Accessibility & localization": "Plan inclusive use and international behavior as product requirements.",
        "Identity, privacy & security": "Set access boundaries and security/privacy obligations with accountable owners.",
        "Integrations, AI & automation": "Capture external contracts, AI operating model, safeguards and evaluation.",
        "Notifications, search & platform capabilities": "Describe the supporting capabilities and system touchpoints users rely on.",
        "Quality attributes & operations": "Make quality measurable and assign operational ownership.",
        "Verification & release": "Define evidence, release controls, support readiness and sign-off.",
        "Plan, people & governance": "Turn scope into owned milestones, dependencies, risks and decisions.",
    }

    def __init__(self):
        super().__init__()
        PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        self.settings = QSettings("Rama", "ADBStudio")
        self.zoom_percent = max(80, min(140, int(self.settings.value("zoom_percent", 100))))
        self.appearance = self.settings.value("appearance", "System")
        self.experience_mode = self.settings.value("experience_mode", "Guided")
        self._system_appearance_dark = QApplication.palette().color(QPalette.ColorRole.Window).lightness() < 128
        self.extensions: dict = {}
        self.setWindowTitle(APP_NAME)
        self.resize(1280, 940)
        self.setMinimumSize(900, 660)
        self.controls: dict[str, FieldControl] = {}
        self.section_cards: list[SectionCard] = []
        self.current_path: Path | None = None
        self.dirty = False
        self._building = True
        self._scroll_animation: QPropertyAnimation | None = None
        self._progress_animation: QPropertyAnimation | None = None
        self._theme_animation: QPropertyAnimation | None = None
        self._sidebar_animation: QPropertyAnimation | None = None
        self.sidebar_collapsed = False
        self._make_actions()
        self._build_ui()
        self._connect_change_tracking()
        self._apply_theme(self.appearance, animate=False)
        signal = getattr(QApplication.styleHints(), "colorSchemeChanged", None)
        if signal:
            signal.connect(self._system_theme_changed)
        self._apply_experience_mode(self.experience_mode)
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setSingleShot(True)
        self._refresh_timer.setInterval(250)
        self._refresh_timer.timeout.connect(self.refresh_ui)
        self._building = False
        self.refresh_ui()
        saved_geometry = self.settings.value("window/geometry")
        if saved_geometry:
            self.restoreGeometry(saved_geometry)
        saved_workspace = self.settings.value("window/workspace_splitter")
        if saved_workspace:
            self.workspace_splitter.restoreState(saved_workspace)

    def _make_actions(self):
        actions = [
            ("New Project", QKeySequence.StandardKey.New, self.new_project),
            ("Open Project…", QKeySequence.StandardKey.Open, self.open_project),
            ("Save Project", QKeySequence.StandardKey.Save, self.save_project),
            ("Export Brief…", "Ctrl+E", self.export_brief),
            ("Find a section…", QKeySequence.StandardKey.Find, self.focus_search),
            ("Zoom In", QKeySequence.StandardKey.ZoomIn, lambda: self.set_zoom(self.zoom_percent + 5)),
            ("Zoom Out", QKeySequence.StandardKey.ZoomOut, lambda: self.set_zoom(self.zoom_percent - 5)),
        ]
        for text, shortcut, slot in actions:
            action = QAction(text, self)
            action.setShortcut(QKeySequence(shortcut))
            action.triggered.connect(slot)
            self.addAction(action)

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("appRoot")
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        top = QFrame()
        top.setObjectName("topbar")
        top_layout = QVBoxLayout(top)
        top_layout.setContentsMargins(24, 13, 24, 13)
        top_layout.setSpacing(6)
        bar = QHBoxLayout()
        bar.setSpacing(9)
        brand = QVBoxLayout()
        brand.setSpacing(1)
        title = QLabel("Application Design & Brief Studio")
        title.setObjectName("appTitle")
        subtitle = QLabel("Product definition · design · delivery")
        subtitle.setObjectName("subtitle")
        brand.addWidget(title)
        brand.addWidget(subtitle)
        bar.addLayout(brand, 1)

        self.search = QLineEdit()
        self.search.setObjectName("globalSearch")
        self.search.setPlaceholderText("Search sections and fields…")
        self.search.setClearButtonEnabled(True)
        self.search.setMaximumWidth(300)
        self.search.setToolTip("Find a section or field by name. Press Return to jump to the first match. Shortcut: ⌘F / Ctrl+F.")
        self.search.returnPressed.connect(self.search_and_jump)
        self.search.textChanged.connect(self.filter_navigation)
        bar.addWidget(self.search)

        self.mode_combo = SearchPickerComboBox()
        self.mode_combo.addItems(["Guided", "All details"])
        self.mode_combo.setCurrentText(self.experience_mode)
        self.mode_combo.setMaximumWidth(130)
        self.mode_combo.setToolTip("Guided hides advanced prompts without removing their saved answers. All details shows every field.")
        self.mode_combo.currentTextChanged.connect(self._mode_changed)
        bar.addWidget(self.mode_combo)

        self.theme_combo = SearchPickerComboBox()
        self.theme_combo.addItems(["System", "Light", "Dark"])
        self.theme_combo.setCurrentText(self.appearance)
        self.theme_combo.setMaximumWidth(105)
        self.theme_combo.setToolTip("Choose Light, Dark, or follow your macOS appearance setting.")
        self.theme_combo.currentTextChanged.connect(self._theme_changed)
        bar.addWidget(self.theme_combo)
        top_layout.addLayout(bar)

        action_bar = QHBoxLayout()
        action_bar.setSpacing(9)
        action_bar.addStretch(1)
        zoom_label = QLabel("Zoom")
        zoom_label.setObjectName("subtitle")
        action_bar.addWidget(zoom_label)
        self.zoom_out_button = QToolButton()
        self.zoom_out_button.setText("−")
        self.zoom_out_button.setToolTip("Zoom out. Shortcut: ⌘− / Ctrl−.")
        self.zoom_out_button.clicked.connect(lambda: self.set_zoom(self.zoom_percent - 5))
        action_bar.addWidget(self.zoom_out_button)
        self.zoom_display = QLabel(f"{self.zoom_percent}%")
        self.zoom_display.setMinimumWidth(42)
        self.zoom_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.zoom_display.setToolTip("Current interface zoom. Use the adjacent buttons to change text and control size.")
        action_bar.addWidget(self.zoom_display)
        self.zoom_in_button = QToolButton()
        self.zoom_in_button.setText("+")
        self.zoom_in_button.setToolTip("Zoom in. Shortcut: ⌘+ / Ctrl+.")
        self.zoom_in_button.clicked.connect(lambda: self.set_zoom(self.zoom_percent + 5))
        action_bar.addWidget(self.zoom_in_button)
        for text, tip, slot, primary in (
            ("New", "Start a new brief. Unsaved edits are protected.", self.new_project, False),
            ("Open", "Open a saved studio project.", self.open_project, False),
            ("Save", "Save the current project as a local JSON file.", self.save_project, False),
            ("Export", "Export the current brief as Markdown.", self.export_brief, True),
        ):
            button = QPushButton(text)
            button.setToolTip(tip)
            if primary:
                button.setObjectName("primary")
            button.clicked.connect(slot)
            action_bar.addWidget(button)
        top_layout.addLayout(action_bar)
        root.addWidget(top)

        self.workspace_splitter = QSplitter(Qt.Horizontal)
        self.workspace_splitter.setChildrenCollapsible(False)
        self.workspace_splitter.setHandleWidth(1)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setMinimumWidth(218)
        self.sidebar.setMaximumWidth(268)
        side_layout = QVBoxLayout(self.sidebar)
        side_layout.setContentsMargins(14, 19, 12, 14)
        side_layout.setSpacing(10)
        nav_heading = QHBoxLayout()
        side_title = QLabel("YOUR BRIEF")
        side_title.setObjectName("sideEyebrow")
        side_title.setToolTip("Navigate directly to any part of the continuous design brief.")
        nav_heading.addWidget(side_title, 1)
        self.sidebar_toggle = QToolButton()
        self.sidebar_toggle.setText("‹")
        self.sidebar_toggle.setToolTip("Collapse the section navigator. The full form remains available by scrolling.")
        self.sidebar_toggle.setAccessibleName("Collapse section navigator")
        self.sidebar_toggle.clicked.connect(self._toggle_sidebar)
        nav_heading.addWidget(self.sidebar_toggle)
        side_layout.addLayout(nav_heading)
        self.side_title = side_title
        self.coverage_label = QLabel("0 of 0 fields answered")
        self.coverage_label.setObjectName("coverageLabel")
        self.coverage_label.setWordWrap(True)
        self.coverage_label.setToolTip("Coverage is a helpful overview, not a readiness score. Some fields may not apply.")
        side_layout.addWidget(self.coverage_label)
        self.coverage = QProgressBar()
        self.coverage.setRange(0, 100)
        self.coverage.setValue(0)
        self.coverage.setTextVisible(False)
        self.coverage.setToolTip("Share of currently visible fields with an answer.")
        side_layout.addWidget(self.coverage)
        self.section_nav = QListWidget()
        self.section_nav.setObjectName("sectionNav")
        self.section_nav.setSpacing(1)
        self.section_nav.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.section_nav.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.section_nav.setToolTip("Select a section to smoothly scroll the brief to it.")
        self.nav_items: list[QListWidgetItem] = []
        for index, (number, name, fields) in enumerate(SECTIONS):
            item = QListWidgetItem(f"{number}   {name}")
            item.setData(Qt.ItemDataRole.UserRole, index)
            item.setToolTip(f"Go to {name}. {len(fields)} prompts.")
            self.section_nav.addItem(item)
            self.nav_items.append(item)
        self.section_nav.currentRowChanged.connect(self.jump_to_section)
        side_layout.addWidget(self.section_nav, 1)
        self.draft_status = QLabel("New brief · not saved")
        self.draft_status.setObjectName("draftStatus")
        self.draft_status.setWordWrap(True)
        self.draft_status.setToolTip("Your edits are saved only when you choose Save. Use Export to review the generated brief before saving it.")
        side_layout.addWidget(self.draft_status)
        self.workspace_splitter.addWidget(self.sidebar)

        self.form_scroll = QScrollArea()
        self.form_scroll.setObjectName("formScroll")
        self.form_scroll.setWidgetResizable(True)
        self.form_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.form_page = QWidget()
        self.form_page.setObjectName("page")
        page_layout = QVBoxLayout(self.form_page)
        page_layout.setContentsMargins(48, 36, 48, 48)
        page_layout.setSpacing(28)

        hero = QFrame()
        hero.setObjectName("hero")
        hl = QVBoxLayout(hero)
        hl.setContentsMargins(38, 34, 38, 34)
        hl.setSpacing(14)
        eyebrow = QLabel("A THOUGHTFUL PLAN FOR WHAT YOU’RE BUILDING")
        eyebrow.setObjectName("heroEyebrow")
        headline = QLabel("Start with the product.\nBuild with clarity.")
        headline.setObjectName("heroTitle")
        headline.setWordWrap(True)
        headline.setToolTip("A concise statement of this workspace’s purpose.")
        copy = QLabel("Bring product, design, engineering, security and operations into one coherent plan. Record what is known, make uncertainty visible, and shape a brief your team can act on.")
        copy.setObjectName("heroBody")
        copy.setWordWrap(True)
        copy.setMaximumWidth(820)
        hl.addWidget(eyebrow)
        hl.addWidget(headline)
        hl.addWidget(copy)
        self.smart_hint = QLabel("Suggestions are starting points. They adapt to your choices and never replace them silently.")
        self.smart_hint.setObjectName("smartHint")
        self.smart_hint.setWordWrap(True)
        self.smart_hint.setToolTip("The studio highlights sensible defaults, reveals relevant follow-up fields and preserves existing selections when context changes.")
        hl.addWidget(self.smart_hint)
        kind_row = QHBoxLayout()
        kind_label = QLabel("Product type")
        kind_label.setProperty("class", "fieldLabel")
        self.product_type = SearchPickerComboBox()
        self.product_type.addItems(["Application", "Mobile application", "Desktop application", "Web application", "AI application", "Enterprise application", "Service / API", "Custom product"])
        self.product_type.setMaximumWidth(300)
        self.product_type.setToolTip("Choose the main lens for this brief. This labels the exported document; it does not change or remove your answers.")
        kind_row.addWidget(kind_label)
        kind_row.addWidget(self.product_type)
        kind_row.addStretch(1)
        hl.addSpacing(5)
        hl.addLayout(kind_row)
        page_layout.addWidget(hero)

        self.section_cards = []
        for number, name, fields in SECTIONS:
            card = SectionCard(number, name, fields, self)
            self.section_cards.append(card)
            self.controls.update(card.controls)
            page_layout.addWidget(card)
        page_layout.addStretch(1)
        self.form_scroll.setWidget(self.form_page)
        self.workspace_splitter.addWidget(self.form_scroll)
        self.workspace_splitter.setStretchFactor(1, 1)
        self.workspace_splitter.setSizes([238, 1042])
        root.addWidget(self.workspace_splitter, 1)
        self.setCentralWidget(central)
        self.statusBar().showMessage("Ready · Blank fields are open decisions, not assumptions.")
        self.form_scroll.verticalScrollBar().valueChanged.connect(self.sync_navigation)

    def _connect_change_tracking(self):
        for field in self.controls.values():
            if isinstance(field.control, QLineEdit):
                field.control.textChanged.connect(self.mark_dirty)
            elif isinstance(field.control, CheckableComboBox):
                field.control.selectionChanged.connect(self.mark_dirty)
            elif isinstance(field.control, QComboBox):
                field.control.currentTextChanged.connect(self.mark_dirty)
            elif isinstance(field.control, QPlainTextEdit):
                field.control.textChanged.connect(self.mark_dirty)
            elif isinstance(field.control, QDateEdit):
                field.control.dateChanged.connect(self.mark_dirty)
            elif isinstance(field.control, QSpinBox):
                field.control.valueChanged.connect(self.mark_dirty)
            if hasattr(field, "_custom"):
                field._custom.textChanged.connect(self.mark_dirty)
            if hasattr(field, "custom_input"):
                field.custom_input.textChanged.connect(self.mark_dirty)
            if hasattr(field, "detail"):
                field.detail.textChanged.connect(self.mark_dirty)
        self.product_type.currentTextChanged.connect(self.mark_dirty)
        self.product_type.currentTextChanged.connect(self._update_conditional_fields)
        for key in ("platforms", "ai_capability"):
            self.controls[key].control.selectionChanged.connect(self._update_conditional_fields)
        for key in ("product_category", "business_model", "account_model"):
            self.controls[key].control.currentTextChanged.connect(self._update_conditional_fields)

    def _theme_changed(self, theme: str):
        self.appearance = theme
        self.settings.setValue("appearance", theme)
        self._apply_theme(theme, animate=True)

    def _system_is_dark(self) -> bool:
        try:
            return QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
        except (AttributeError, TypeError):
            return self._system_appearance_dark

    def _system_theme_changed(self, *_):
        if self.appearance == "System":
            self._apply_theme("System", animate=True)

    @staticmethod
    def _scaled_stylesheet(style: str, percent: int) -> str:
        factor = percent / 100
        return re.sub(r"(-?\d+(?:\.\d+)?)px",
                      lambda match: f"{float(match.group(1)) * factor:.2f}px", style)

    def set_zoom(self, percent: int):
        self.zoom_percent = max(80, min(140, int(percent)))
        if hasattr(self, "zoom_display"):
            self.zoom_display.setText(f"{self.zoom_percent}%")
            self.search.setMaximumWidth(max(200, min(340, round(300 * 100 / self.zoom_percent))))
            margin = max(20, 48 - round(max(0, self.zoom_percent - 100) * 0.7))
            self.form_page.layout().setContentsMargins(margin, 36, margin, 48)
        self.settings.setValue("zoom_percent", self.zoom_percent)
        self._apply_theme(self.appearance, animate=False)

    def _apply_theme(self, theme: str, animate: bool = True):
        dark = self._system_is_dark() if theme == "System" else theme == "Dark"
        self.setStyleSheet(self._scaled_stylesheet(DARK_STYLE if dark else LIGHT_STYLE,
                                                   getattr(self, "zoom_percent", 100)))
        palette = QApplication.palette()
        if dark:
            colors = {
                QPalette.ColorRole.Window: "#171717", QPalette.ColorRole.WindowText: "#f2f2f2",
                QPalette.ColorRole.Base: "#363636", QPalette.ColorRole.AlternateBase: "#292929",
                QPalette.ColorRole.Text: "#f2f2f2", QPalette.ColorRole.Button: "#252525",
                QPalette.ColorRole.ButtonText: "#eeeeee", QPalette.ColorRole.ToolTipBase: "#292929",
                QPalette.ColorRole.ToolTipText: "#f2f2f2", QPalette.ColorRole.Highlight: "#4779cf",
                QPalette.ColorRole.HighlightedText: "#ffffff", QPalette.ColorRole.PlaceholderText: "#858585",
            }
        else:
            colors = {
                QPalette.ColorRole.Window: "#f7f7f7", QPalette.ColorRole.WindowText: "#202020",
                QPalette.ColorRole.Base: "#eaeaea", QPalette.ColorRole.AlternateBase: "#f3f3f3",
                QPalette.ColorRole.Text: "#202020", QPalette.ColorRole.Button: "#f4f4f4",
                QPalette.ColorRole.ButtonText: "#202020", QPalette.ColorRole.ToolTipBase: "#252525",
                QPalette.ColorRole.ToolTipText: "#f2f2f2", QPalette.ColorRole.Highlight: "#2563eb",
                QPalette.ColorRole.HighlightedText: "#ffffff", QPalette.ColorRole.PlaceholderText: "#858585",
            }
        for role, color in colors.items():
            palette.setColor(role, QColor(color))
        QApplication.setPalette(palette)
        if animate and self.centralWidget():
            from PySide6.QtWidgets import QGraphicsOpacityEffect
            effect = QGraphicsOpacityEffect(self.centralWidget())
            self.centralWidget().setGraphicsEffect(effect)
            effect.setOpacity(0.88)
            self._theme_animation = QPropertyAnimation(effect, b"opacity", self)
            self._theme_animation.setDuration(190)
            self._theme_animation.setStartValue(0.88)
            self._theme_animation.setEndValue(1.0)
            self._theme_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._theme_animation.finished.connect(lambda: self.centralWidget().setGraphicsEffect(None))
            self._theme_animation.start()

    def _mode_changed(self, mode: str):
        self.experience_mode = mode
        self.settings.setValue("experience_mode", mode)
        self._apply_experience_mode(mode)
        self.update_coverage()

    def _apply_experience_mode(self, mode: str):
        show_advanced = mode == "All details"
        for card in self.section_cards:
            card.set_advanced_visible(show_advanced)
        self._update_conditional_fields()
        self.statusBar().showMessage(
            "Guided view shows the core prompts; hidden advanced answers remain saved." if not show_advanced
            else "All details are visible.", 4000)

    def _toggle_sidebar(self):
        self.sidebar_collapsed = not self.sidebar_collapsed
        collapsing = self.sidebar_collapsed
        target = 68 if collapsing else 248
        self.sidebar.setMinimumWidth(0)
        self._sidebar_animation = QPropertyAnimation(self.sidebar, b"maximumWidth", self)
        self._sidebar_animation.setDuration(230)
        self._sidebar_animation.setStartValue(self.sidebar.width())
        self._sidebar_animation.setEndValue(target)
        self._sidebar_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._sidebar_animation.finished.connect(
            lambda: self.sidebar.setMinimumWidth(68 if self.sidebar_collapsed else 218))
        self._sidebar_animation.start()
        self.side_title.setVisible(not collapsing)
        self.coverage_label.setVisible(not collapsing)
        self.draft_status.setVisible(not collapsing)
        self.sidebar_toggle.setText("›" if collapsing else "‹")
        self.sidebar_toggle.setToolTip("Expand the section navigator." if collapsing else
                                       "Collapse the section navigator. The full form remains available by scrolling.")
        for index, (number, title, _fields) in enumerate(SECTIONS):
            if collapsing:
                self.nav_items[index].setText(number)
            else:
                self.nav_items[index].setText(f"{number}   {title}")
        self.statusBar().showMessage("Section navigator collapsed." if collapsing else "Section navigator expanded.", 2200)

    def focus_search(self):
        self.search.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.search.selectAll()

    def filter_navigation(self, query: str):
        terms = [part.casefold() for part in query.strip().split() if part]
        first_match = None
        for index, ((number, title, fields), item) in enumerate(zip(SECTIONS, self.nav_items)):
            searchable = " ".join([title] + [f["label"] for f in fields]).casefold()
            matches = not terms or all(term in searchable for term in terms)
            self.section_nav.setRowHidden(index, not matches)
            if matches and first_match is None:
                first_match = index
        self.search.setProperty("hasResults", first_match is not None)
        self.search.style().unpolish(self.search)
        self.search.style().polish(self.search)

    def sync_navigation(self, scroll_value: int):
        active = 0
        for index, card in enumerate(self.section_cards):
            page_y = card.mapTo(self.form_page, card.rect().topLeft()).y()
            if page_y <= scroll_value + 24:
                active = index
            else:
                break
        if active != self.section_nav.currentRow():
            self.section_nav.blockSignals(True)
            self.section_nav.setCurrentRow(active)
            self.section_nav.blockSignals(False)

    @staticmethod
    def _selected(value) -> list[str]:
        if isinstance(value, dict) and "selected" in value:
            return list(value.get("selected") or [])
        return list(value) if isinstance(value, list) else []

    @staticmethod
    def _choice(value) -> str:
        return str(value.get("choice", "")) if isinstance(value, dict) else str(value or "")

    def _set_conditional(self, key: str, visible: bool):
        if not hasattr(self, "_conditional_hidden"):
            self._conditional_hidden = set()
        if visible:
            self._conditional_hidden.discard(key)
        else:
            self._conditional_hidden.add(key)
        show_advanced = self.experience_mode == "All details"
        for card in self.section_cards:
            if key in card.field_widgets:
                is_advanced = key in ADVANCED_KEYS
                card.set_field_visible(key, visible and (show_advanced or not is_advanced))

    def _update_conditional_fields(self, *_):
        if not getattr(self, "controls", None) or not hasattr(self, "smart_hint"):
            return
        active_platforms = self.controls["platforms"].value(include_unavailable=False)
        platforms = set(self._selected(active_platforms))
        category = self._choice(self.controls["product_category"].value())
        business = self._choice(self.controls["business_model"].value())
        account_model = self._choice(self.controls["account_model"].value())
        ai_features = self._selected(self.controls["ai_capability"].value())
        product_type = self.product_type.currentText()
        mobile = product_type == "Mobile application"
        desktop = product_type == "Desktop application"
        mobile_platforms = MOBILE_PLATFORM_OPTIONS
        desktop_platforms = DESKTOP_PLATFORM_OPTIONS
        platform_control = self.controls["platforms"].control
        incompatible_platforms = ((desktop_platforms | {"tvOS", "Android TV"}) if mobile
                                 else (mobile_platforms | {"tvOS", "Android TV"}) if desktop else set())
        self._set_check_options("platforms", incompatible_platforms, product_type)

        incompatible_surfaces = ((DESKTOP_SURFACE_OPTIONS) if mobile else
                                 (MOBILE_SURFACE_OPTIONS) if desktop else set())
        self._set_check_options("surfaces", incompatible_surfaces, product_type)

        incompatible_deployments = ((DESKTOP_DEPLOYMENT_OPTIONS - MOBILE_DEPLOYMENT_OPTIONS) if mobile else
                                    (MOBILE_DEPLOYMENT_OPTIONS - DESKTOP_DEPLOYMENT_OPTIONS) if desktop else set())
        self._set_check_options("deployment", incompatible_deployments, product_type)

        incompatible_clients = (DESKTOP_ONLY_CLIENT_OPTIONS if mobile else
                                MOBILE_ONLY_CLIENT_OPTIONS if desktop else set())
        client_field = self.controls["client_technology"]
        client = client_field.control
        for index in range(client.count()):
            option = client.itemText(index)
            item = client.model().item(index) if hasattr(client.model(), "item") else None
            if item:
                permitted = option not in incompatible_clients
                item.setEnabled(permitted)
                item.setToolTip(self._availability_tooltip(option, permitted, product_type))

        active_platforms = self.controls["platforms"].value(include_unavailable=False)
        platforms = set(self._selected(active_platforms))

        self._set_conditional("android_config", "Android" in platforms or "Android tablet" in platforms)
        self._set_conditional("ios_config", "iOS" in platforms or "iPadOS" in platforms)
        self._set_conditional("desktop_config", desktop or bool(platforms & desktop_platforms))
        ai_enabled = bool(ai_features and "No AI features" not in ai_features)
        for key in ("ai_execution", "ai_data", "ai_safeguards", "ai_evaluation"):
            self._set_conditional(key, ai_enabled)
        saas_enabled = (category == "SaaS" or business in {"Subscription", "Per-seat / enterprise", "Usage-based"}
                        or account_model == "Organization / tenant accounts")
        self._set_conditional("saas_capabilities", saas_enabled)
        payment_enabled = category in {"E-commerce", "Marketplace"} or business in {
            "Subscription", "Freemium", "Usage-based", "Marketplace commission"}
        self._set_conditional("payments", payment_enabled)

        hint_parts = []
        if mobile:
            hint_parts.append("Mobile-only platform choices are active; desktop choices are unavailable.")
        elif desktop:
            hint_parts.append("Desktop-only platform choices are active; mobile choices are unavailable.")
        if ai_enabled:
            hint_parts.append("AI provider, data handling and safety prompts are available.")
        if saas_enabled:
            hint_parts.append("Subscription and organization planning is available.")
        if not hint_parts:
            hint_parts.append("Suggestions adapt to your choices and never replace your decisions silently.")
        self.smart_hint.setText(" ".join(hint_parts))

        platforms_note = ""
        if mobile and platforms & {"iOS", "iPadOS"} and platforms & {"Android", "Android tablet"}:
            platforms_note = "For a two-platform mobile app, compare cross-platform sharing against native platform behavior and team expertise."
        elif mobile and platforms & {"iOS", "iPadOS"}:
            platforms_note = "For iOS, review SwiftUI, Human Interface Guidelines, Dynamic Type and App Store requirements."
        elif mobile and platforms & {"Android", "Android tablet"}:
            platforms_note = "For Android, review Jetpack Compose, Material guidance, edge-to-edge behavior and Play requirements."
        elif desktop:
            platforms_note = "For desktop, compare native platform support, window behavior, signing and distribution before choosing a framework."
        if platforms_note:
            client_field.control.setToolTip(client_field._guidance(client_field.spec) + "\n\nContextual guidance: " + platforms_note)

    @staticmethod
    def _availability_tooltip(option: str, permitted: bool, product_type: str) -> str:
        if permitted:
            return f"{option} is available for this product type."
        return (f"{option} is unavailable for {product_type.lower()}. Its current value is preserved in the project "
                "and returns if you switch product type.")

    def _set_check_options(self, key: str, unavailable: set[str], product_type: str):
        control = self.controls[key].control
        for option in control.option_names():
            permitted = option not in unavailable
            control.set_option_enabled(
                option, permitted, self._availability_tooltip(option, permitted, product_type))

    def values_for_brief(self) -> dict:
        values = self.values()
        for key in getattr(self, "_conditional_hidden", set()):
            values.pop(key, None)
        platform_value = values.get("platforms")
        if isinstance(platform_value, dict):
            active = self.controls["platforms"].value(include_unavailable=False)
            platform_value = dict(platform_value)
            platform_value["selected"] = active.get("selected", [])
            values["platforms"] = platform_value
        for key in ("surfaces", "deployment"):
            value = values.get(key)
            if isinstance(value, dict) and "selected" in value:
                active = self.controls[key].value(include_unavailable=False)
                filtered = dict(value)
                filtered["selected"] = active.get("selected", [])
                values[key] = filtered
        client_value = values.get("client_technology")
        if isinstance(client_value, dict) and client_value.get("choice"):
            item = self.controls["client_technology"].control
            index = item.findText(client_value["choice"])
            if index >= 0 and not item.model().item(index).isEnabled():
                values.pop("client_technology", None)
        return values

    def search_and_jump(self):
        query = self.search.text().strip().casefold()
        if not query:
            return
        for index, (number, title, fields) in enumerate(SECTIONS):
            for spec in fields:
                if query in spec["label"].casefold() or query in spec["key"].casefold() or query in title.casefold():
                    self.mode_combo.setCurrentText("All details")
                    self.section_nav.setCurrentRow(index)
                    self.focus_field(spec["key"])
                    return
        self.statusBar().showMessage("No matching section or field. Try a shorter search.", 3500)

    def focus_field(self, key: str):
        field = self.controls.get(key)
        if not field:
            return
        target = field
        point = target.mapTo(self.form_page, target.rect().topLeft())
        scrollbar = self.form_scroll.verticalScrollBar()
        end = max(0, point.y() - 24)
        self._scroll_animation = QPropertyAnimation(scrollbar, b"value", self)
        self._scroll_animation.setDuration(360)
        self._scroll_animation.setStartValue(scrollbar.value())
        self._scroll_animation.setEndValue(end)
        self._scroll_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._scroll_animation.start()
        QTimer.singleShot(380, lambda: field.control.setFocus(Qt.FocusReason.OtherFocusReason))

    def jump_to_section(self, row: int):
        if row < 0 or row >= len(self.section_cards):
            return
        card = self.section_cards[row]
        point = card.mapTo(self.form_page, card.rect().topLeft())
        scrollbar = self.form_scroll.verticalScrollBar()
        self._scroll_animation = QPropertyAnimation(scrollbar, b"value", self)
        self._scroll_animation.setDuration(390)
        self._scroll_animation.setStartValue(scrollbar.value())
        self._scroll_animation.setEndValue(max(0, point.y() - 12))
        self._scroll_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._scroll_animation.start()

    def update_coverage(self):
        answered = total = 0
        for _, _, specs in SECTIONS:
            for spec in specs:
                if self.experience_mode != "All details" and spec["key"] in ADVANCED_KEYS:
                    continue
                total += 1
                value = self.controls[spec["key"]].value()
                if isinstance(value, dict) and "selected" in value:
                    has_answer = bool(value.get("selected"))
                elif isinstance(value, dict) and "choice" in value:
                    has_answer = bool(value.get("choice") or value.get("custom") or value.get("detail"))
                else:
                    has_answer = bool(value)
                answered += has_answer
        percent = round(answered * 100 / total) if total else 0
        self.coverage_label.setText(f"{answered} of {total} prompts have a starting point · {percent}%")
        if self._progress_animation and self._progress_animation.state() == QPropertyAnimation.State.Running:
            self._progress_animation.stop()
        self._progress_animation = QPropertyAnimation(self.coverage, b"value", self)
        self._progress_animation.setDuration(260)
        self._progress_animation.setStartValue(self.coverage.value())
        self._progress_animation.setEndValue(percent)
        self._progress_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._progress_animation.start()
        for index, (number, title, specs) in enumerate(SECTIONS):
            visible = [spec for spec in specs if self.experience_mode == "All details" or spec["key"] not in ADVANCED_KEYS]
            section_answered = 0
            for spec in visible:
                value = self.controls[spec["key"]].value()
                if isinstance(value, dict) and "selected" in value:
                    section_answered += bool(value.get("selected"))
                elif isinstance(value, dict) and "choice" in value:
                    section_answered += bool(value.get("choice") or value.get("custom") or value.get("detail"))
                else:
                    section_answered += bool(value)
            self.nav_items[index].setText(number if self.sidebar_collapsed else f"{number}   {title}")
            self.nav_items[index].setToolTip(
                f"Go to {title}. {section_answered} of {len(visible)} visible prompts have a starting point. "
                "Suggestions remain provisional until confirmed.")

    def update_save_state(self):
        if self.dirty:
            self.draft_status.setText("Unsaved changes · Save to keep them")
            self.statusBar().showMessage("Unsaved changes · Save to keep this project.")
        elif self.current_path:
            self.draft_status.setText(f"Saved · {self.current_path.name}")
        else:
            self.draft_status.setText("New brief · not saved")

    def values(self) -> dict:
        return {key: control.value() for key, control in self.controls.items()}

    def refresh_ui(self):
        self._update_conditional_fields()
        self.update_coverage()
        name = self.current_path.name if self.current_path else "Unsaved project"
        self.setWindowTitle(("● " if self.dirty else "") + APP_NAME + f" — {name}")
        self.update_save_state()

    def mark_dirty(self, *_):
        if self._building:
            return
        self.dirty = True
        self.update_save_state()
        self._refresh_timer.start()

    def _confirm_unsaved(self, action: str) -> bool:
        if not self.dirty:
            return True
        answer = QMessageBox.question(
            self, "Unsaved changes",
            f"Save your changes before {action}?",
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard |
            QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )
        if answer == QMessageBox.StandardButton.Cancel:
            return False
        if answer == QMessageBox.StandardButton.Save:
            return self.save_project()
        return True

    def new_project(self):
        if not self._confirm_unsaved("starting a new brief"):
            return
        self._building = True
        for spec in (field for _, _, fields in SECTIONS for field in fields):
            if spec["kind"] == "checks":
                default = {"selected": list(spec.get("default", [])),
                           "recommended": bool(spec.get("recommendation"))}
            elif spec["kind"] in ("combo", "guided") and spec.get("recommendation_reason"):
                default = {"choice": spec["default"], "custom": "", "detail": "", "recommended": True}
            else:
                default = spec["default"]
            self.controls[spec["key"]].set_value(default)
        self.product_type.setCurrentIndex(0)
        self._building = False
        self.current_path = None
        self.extensions = {}
        self.dirty = False
        self.search.clear()
        self.section_nav.setCurrentRow(0)
        self.form_scroll.verticalScrollBar().setValue(0)
        self._refresh_timer.start()
        self.statusBar().showMessage("New brief · edits are saved when you choose Save.", 4000)

    def save_project(self) -> bool:
        path = self.current_path
        if path is None:
            name = safe_filename(self.controls["product_name"].value())
            picked, _ = QFileDialog.getSaveFileName(
                self, "Save project", str(PROJECTS_DIR / f"{name}.json"),
                "Studio project (*.json)")
            if not picked:
                return False
            path = Path(picked)
        if path.suffix.lower() != ".json":
            path = path.with_suffix(".json")
        try:
            persist_project(path, ProjectDocument(
                product_type=self.product_type.currentText(), values=self.values(),
                extensions=getattr(self, "extensions", {})))
        except (OSError, TypeError, ValueError) as exc:
            QMessageBox.critical(self, "Could not save project", str(exc))
            return False
        self.current_path = path
        self.dirty = False
        self._refresh_timer.start()
        self.statusBar().showMessage(f"Saved project · {path}", 5000)
        return True

    def open_project(self):
        if not self._confirm_unsaved("opening another project"):
            return
        picked, _ = QFileDialog.getOpenFileName(
            self, "Open studio project", str(PROJECTS_DIR), "Studio project (*.json)")
        if not picked:
            return
        try:
            project = load_project(Path(picked))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            QMessageBox.critical(self, "Could not open project", str(exc))
            return

        # The loader validates and fills every current field before this point.
        # Block change tracking and replace the full form so values can never
        # bleed over from the project that was previously open.
        self._building = True
        try:
            for spec in (field for _, _, fields in SECTIONS for field in fields):
                value = project.values.get(spec["key"], spec["default"])
                self.controls[spec["key"]].set_value(value)
            self.product_type.setCurrentText(project.product_type)
            self.extensions = project.extensions
            self.current_path = Path(picked)
            self.dirty = False
        finally:
            self._building = False
        self.search.clear()
        self.section_nav.setCurrentRow(0)
        self.form_scroll.verticalScrollBar().setValue(0)
        self._refresh_timer.start()
        self.statusBar().showMessage(f"Opened project · {picked}", 5000)

    def export_brief(self):
        markdown = build_brief(self.values_for_brief(), self.product_type.currentText())
        dialog = BriefPreviewDialog(markdown, lambda: self._save_brief_as(markdown, dialog), self)
        dialog.exec()

    def _save_brief_as(self, markdown: str, parent: QWidget) -> bool:
        name = safe_filename(self.controls["product_name"].value())
        picked, _ = QFileDialog.getSaveFileName(
            parent, "Save design brief", str(EXPORTS_DIR / f"{name}.md"),
            "Markdown brief (*.md)")
        if not picked:
            return False
        export_path = Path(picked)
        if export_path.suffix.lower() != ".md":
            export_path = export_path.with_suffix(".md")
        try:
            from ..services.project_store import atomic_write_text
            atomic_write_text(export_path, markdown)
        except OSError as exc:
            QMessageBox.critical(parent, "Could not export brief", str(exc))
            return False
        self.statusBar().showMessage(f"Exported brief · {export_path}", 5000)
        return True

    def closeEvent(self, event):
        if not self._confirm_unsaved("quitting"):
            event.ignore()
            return
        self.settings.setValue("window/geometry", self.saveGeometry())
        self.settings.setValue("window/workspace_splitter", self.workspace_splitter.saveState())
        event.accept()
