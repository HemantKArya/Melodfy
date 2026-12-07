"""Melodfy — Cross-Platform Piano Audio-to-MIDI Desktop App."""
from __future__ import annotations

import os
import sys
import threading
import uuid
import webbrowser
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QObject, QPointF, QRunnable, Qt, QThreadPool, Signal, Slot
from PySide6.QtGui import (
    QColor,
    QDragEnterEvent,
    QDropEvent,
    QFont,
    QIcon,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QShortcut,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListView,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSlider,
    QSplitter,
    QStackedLayout,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
import qtawesome as qta

from download_models import ensure_model_file
from engine import (
    DEFAULT_FRONTEND_ONNX,
    MODEL_PROFILES,
    PRESETS,
    SUPPORTED_EXTENSIONS,
    MelodfyEngine,
    TranscriptionResult,
    detect_available_devices,
)

APP_DIR = Path(__file__).resolve().parent
WINDOW_LOGO_PATH = APP_DIR / "assets" / "melodfy_logo_rounded.png"


STYLESHEET = """
QWidget {
    background-color: #171923;
    color: #f8fafc;
    font-family: "Inter", "Segoe UI", "Ubuntu", sans-serif;
    font-size: 13px;
}
QLabel, QCheckBox {
    background-color: transparent;
}
QFrame#card {
    background-color: #1f2232;
    border: 1px solid #2b3045;
    border-radius: 14px;
}
QLabel#title {
    font-family: "Bahnschrift SemiLight Condensed", "DIN Condensed", "Ubuntu Condensed", "Liberation Sans Narrow", sans-serif;
    font-size: 28pt;
    font-weight: 600;
    color: #e7e7e7;
}
QLabel#subtitle {
    font-size: 12px;
    color: #94a3b8;
}
QLabel#fieldLabel {
    font-size: 12px;
    font-weight: 600;
    color: #cbd5e1;
}
QLabel#sectionHeader {
    font-size: 11px;
    font-weight: 700;
    color: #7c879e;
    letter-spacing: 0.8px;
}
QLabel#emptyHint {
    color: #7c879e;
    font-size: 13px;
}
QPushButton {
    background-color: #272c40;
    color: #f8fafc;
    border: 1px solid #353c56;
    border-radius: 14px;
    padding: 8px 16px;
    min-height: 20px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #313750;
    border-color: #485173;
}
QPushButton:pressed {
    background-color: #212536;
}
QPushButton:disabled {
    background-color: #1c1f2e;
    color: #5b6478;
    border-color: #262a3d;
}
QPushButton#addFilesBtn {
    background-color: #0e4f5c;
    border: none;
    color: #ffffff;
}
QPushButton#addFilesBtn:hover { background-color: #126373; }
QPushButton#addFolderBtn {
    background-color: #0891b2;
    border: none;
    color: #ffffff;
}
QPushButton#addFolderBtn:hover { background-color: #09a6cc; }
QPushButton#primaryBtn {
    background-color: #10b981;
    color: #071912;
    border: none;
    font-size: 14px;
    font-weight: 700;
    min-height: 24px;
    padding: 10px 20px;
}
QPushButton#primaryBtn:hover {
    background-color: #1cd195;
}
QPushButton#primaryBtn:disabled {
    background-color: #18382e;
    color: #537a6c;
}
QPushButton#dangerBtn {
    background-color: #dc2626;
    color: #ffffff;
    border: none;
}
QPushButton#dangerBtn:hover {
    background-color: #ef4444;
}
QPushButton#dangerBtn:disabled {
    background-color: #3a1f24;
    color: #7d5359;
}
QListView {
    background-color: #24283b;
    border: 1px solid #2f354d;
    border-radius: 12px;
    padding: 8px;
    outline: none;
}
QListView::item {
    padding: 8px 10px;
    border-radius: 8px;
    margin: 2px 0px;
}
QListView::item:selected {
    background-color: #313854;
}
QComboBox {
    background-color: #24283b;
    border: 1px solid #353c56;
    border-radius: 9px;
    padding: 6px 12px;
    min-height: 24px;
    color: #f8fafc;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox QAbstractItemView {
    background-color: #24283b;
    border: 1px solid #353c56;
    selection-background-color: #313854;
    color: #f8fafc;
}
QCheckBox {
    spacing: 8px;
    color: #e2e8f0;
}
QTextEdit#logBox {
    background-color: #24283b;
    border: 1px solid #2f354d;
    border-radius: 12px;
    padding: 10px;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11px;
    color: #cbd5e1;
}
QProgressBar {
    background-color: #132d25;
    border: none;
    border-radius: 9px;
    text-align: center;
    height: 18px;
    font-size: 11px;
    font-weight: 700;
    color: #ffffff;
}
QProgressBar::chunk {
    background-color: #10b981;
    border-radius: 9px;
}
QSlider {
    min-height: 22px;
}
QSlider::groove:horizontal {
    height: 5px;
    background: #2f354d;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #10b981;
    width: 15px;
    height: 15px;
    margin: -5px 0;
    border-radius: 7px;
}
QScrollBar:vertical {
    background: #1b1e2d;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #3d4563;
    border-radius: 4px;
    min-height: 24px;
}
"""


@dataclass
class QueueItem:
    uid: str
    path: str
    name: str
    status: int = 0  # 0=queued, -1=processing, 1=done, 2=error
    detail: str = "Queued"


class QueueListModel(QAbstractListModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.items: list[QueueItem] = []

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self.items)

    def data(self, index: QModelIndex, role: int):
        if not index.isValid() or not (0 <= index.row() < len(self.items)):
            return None
        item = self.items[index.row()]
        if role == Qt.DisplayRole:
            if item.status == 0:
                return item.name
            return f"{item.name}  ({item.detail})"
        if role == Qt.ToolTipRole:
            return item.path
        if role == Qt.ForegroundRole:
            if item.status == 1:
                return QColor("#86efac")
            if item.status == 2:
                return QColor("#fda4af")
            if item.status == -1:
                return QColor("#fde047")
            return QColor("#f1f5f9")
        if role == Qt.DecorationRole:
            if item.status == 1:
                return qta.icon("fa5s.check-circle", color="#10b981")
            if item.status == -1:
                return qta.icon("fa5s.hourglass-half", color="#facc15")
            if item.status == 2:
                return qta.icon("fa5s.exclamation-circle", color="#f43f5e")
            return qta.icon("fa5s.music", color="#94a3b8")
        return None

    def add_paths(self, paths: list[str]) -> int:
        existing = {it.path for it in self.items if it.status in (0, -1)}
        new_items: list[QueueItem] = []
        for p in paths:
            norm = os.path.normpath(p)
            if norm not in existing and os.path.isfile(norm):
                existing.add(norm)
                new_items.append(QueueItem(uid=uuid.uuid4().hex, path=norm, name=os.path.basename(norm)))
        if new_items:
            row = len(self.items)
            self.beginInsertRows(QModelIndex(), row, row + len(new_items) - 1)
            self.items.extend(new_items)
            self.endInsertRows()
        return len(new_items)

    def update_item(self, uid: str, status: int, detail: str):
        for i, it in enumerate(self.items):
            if it.uid == uid:
                it.status = status
                it.detail = detail
                idx = self.index(i, 0)
                self.dataChanged.emit(idx, idx, [Qt.DisplayRole, Qt.DecorationRole, Qt.ForegroundRole])
                return

    def remove_rows(self, rows: list[int]):
        for r in sorted(set(rows), reverse=True):
            if 0 <= r < len(self.items) and self.items[r].status != -1:
                self.beginRemoveRows(QModelIndex(), r, r)
                self.items.pop(r)
                self.endRemoveRows()

    def clear_all(self):
        self.beginResetModel()
        self.items = [it for it in self.items if it.status == -1]
        self.endResetModel()


class FolderScanSignals(QObject):
    found = Signal(list)
    done = Signal(int)


class FolderScanWorker(QRunnable):
    """Non-blocking background folder scanner."""

    def __init__(self, targets: list[str]):
        super().__init__()
        self.targets = targets
        self.signals = FolderScanSignals()

    @Slot()
    def run(self):
        batch: list[str] = []
        total = 0
        for p in self.targets:
            if os.path.isdir(p):
                for root, _, files in os.walk(p):
                    for fn in sorted(files):
                        if fn.lower().endswith(SUPPORTED_EXTENSIONS):
                            batch.append(os.path.join(root, fn))
                            total += 1
                            if len(batch) >= 50:
                                self.signals.found.emit(batch)
                                batch = []
            elif os.path.isfile(p) and p.lower().endswith(SUPPORTED_EXTENSIONS):
                batch.append(p)
                total += 1
        if batch:
            self.signals.found.emit(batch)
        self.signals.done.emit(total)


class BatchSignals(QObject):
    item_updated = Signal(str, int, str)
    log_message = Signal(str)
    progress_updated = Signal(int, int)
    finished = Signal(int, int)


class BatchWorker(QRunnable):
    """Parallel batch transcription orchestrator using ThreadPoolExecutor."""

    def __init__(
        self,
        items: list[QueueItem],
        output_dir: str | None,
        backbone_path: Path,
        device_key: str,
        workers: int,
        onset_th: float,
        frame_th: float,
        emit_cc64: bool,
        cancel_event: threading.Event,
    ):
        super().__init__()
        self.items = items
        self.output_dir = output_dir
        self.backbone_path = backbone_path
        self.device_key = device_key
        self.workers = max(1, workers)
        self.onset_th = onset_th
        self.frame_th = frame_th
        self.emit_cc64 = emit_cc64
        self.cancel_event = cancel_event
        self.signals = BatchSignals()

    def _run_one(self, engine: MelodfyEngine, item: QueueItem) -> TranscriptionResult:
        out_dir = self.output_dir if self.output_dir else os.path.dirname(item.path)
        out_path = os.path.join(out_dir, f"{Path(item.path).stem}.mid")
        self.signals.item_updated.emit(item.uid, -1, "0%")
        last_pct = [-1]

        def on_chunk(done: int, total: int):
            pct = int(round(100.0 * done / max(1, total)))
            if pct != last_pct[0]:
                last_pct[0] = pct
                self.signals.item_updated.emit(item.uid, -1, f"{pct}%")

        return engine.transcribe_file(
            item.path,
            out_path,
            onset_th=self.onset_th,
            frame_th=self.frame_th,
            emit_cc64=self.emit_cc64,
            progress_cb=on_chunk,
            cancel_event=self.cancel_event,
        )

    @Slot()
    def run(self):
        ok_count = 0
        err_count = 0
        total = len(self.items)

        try:
            frontend_path = (
                ensure_model_file(DEFAULT_FRONTEND_ONNX, log_fn=self.signals.log_message.emit)
                if DEFAULT_FRONTEND_ONNX is not None
                else None
            )
            backbone_path = ensure_model_file(self.backbone_path, log_fn=self.signals.log_message.emit)

            cpu_cnt = os.cpu_count() or 4
            threads_per_worker = max(1, cpu_cnt // self.workers)
            engines = [
                MelodfyEngine(
                    device_key=self.device_key,
                    num_threads=threads_per_worker,
                    frontend_onnx=frontend_path,
                    backbone_onnx=backbone_path,
                )
                for _ in range(self.workers)
            ]
            self.signals.log_message.emit(
                f"Engine ready ({engines[0].active_provider}, {self.workers} worker(s))"
            )

            completed = 0
            with ThreadPoolExecutor(max_workers=self.workers) as pool:
                futures = {
                    pool.submit(self._run_one, engines[i % self.workers], item): item
                    for i, item in enumerate(self.items)
                }
                for fut in as_completed(futures):
                    item = futures[fut]
                    completed += 1
                    try:
                        res = fut.result()
                        ok_count += 1
                        self.signals.item_updated.emit(item.uid, 1, "Done")
                        self.signals.log_message.emit(
                            f"Exported {os.path.basename(res.output_path)} ({res.n_notes} notes)"
                        )
                    except Exception as exc:
                        err_count += 1
                        msg = "Cancelled" if self.cancel_event.is_set() else str(exc)
                        self.signals.item_updated.emit(item.uid, 2, "Failed")
                        self.signals.log_message.emit(f"Failed {item.name}: {msg}")
                    self.signals.progress_updated.emit(completed, total)
        except Exception as exc:
            self.signals.log_message.emit(f"Error: {exc}")
            for it in self.items:
                self.signals.item_updated.emit(it.uid, 2, "Failed")
            err_count = len(self.items)

        self.signals.finished.emit(ok_count, err_count)


class DragDropQueueView(QListView):
    pathsDropped = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setSelectionMode(QListView.ExtendedSelection)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        paths = [u.toLocalFile() for u in event.mimeData().urls() if u.toLocalFile()]
        if paths:
            self.pathsDropped.emit(paths)


def _make_sparkle_pixmap(size: int = 34) -> QPixmap:
    """Render a crisp, colorful outlined 3-star sparkle icon consistent across Windows/macOS/Linux."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)

    def _draw_star(cx: float, cy: float, r_out: float, r_in: float, c_top: str, c_bot: str):
        path = QPainterPath()
        pts = [
            QPointF(cx, cy - r_out),
            QPointF(cx + r_in, cy - r_in),
            QPointF(cx + r_out, cy),
            QPointF(cx + r_in, cy + r_in),
            QPointF(cx, cy + r_out),
            QPointF(cx - r_in, cy + r_in),
            QPointF(cx - r_out, cy),
            QPointF(cx - r_in, cy - r_in),
        ]
        path.moveTo(pts[0])
        for pt in pts[1:]:
            path.lineTo(pt)
        path.closeSubpath()
        grad = QLinearGradient(cx, cy - r_out, cx, cy + r_out)
        grad.setColorAt(0.0, QColor(c_top))
        grad.setColorAt(1.0, QColor(c_bot))
        p.setBrush(grad)
        p.setPen(QPen(QColor("#0b0d14"), max(1.4, size * 0.055), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(path)

    _draw_star(size * 0.42, size * 0.56, size * 0.36, size * 0.11, "#fde047", "#f59e0b")
    _draw_star(size * 0.77, size * 0.25, size * 0.19, size * 0.06, "#7dd3fc", "#0ea5e9")
    _draw_star(size * 0.79, size * 0.76, size * 0.15, size * 0.05, "#fed7aa", "#fb923c")
    p.end()
    return pm


class MelodfyApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Melodfy✨")
        self.resize(1040, 720)
        self.setMinimumSize(900, 650)
        if WINDOW_LOGO_PATH.exists():
            self.setWindowIcon(QIcon(str(WINDOW_LOGO_PATH)))

        self.threadpool = QThreadPool.globalInstance()
        self.output_dir: str | None = None
        self.cancel_event = threading.Event()
        self._is_running = False

        self._build_ui()
        self.setStyleSheet(STYLESHEET)
        self._log("Ready. Drop audio files or click Add Files.")

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 14)
        root.setSpacing(14)

        # Header (Melodfy title + colorful sparkle + progress bar on the right)
        hdr = QHBoxLayout()
        hdr.setSpacing(8)
        title_lbl = QLabel("Melodfy")
        title_lbl.setObjectName("title")
        title_font = QFont()
        title_font.setFamilies(["Bahnschrift SemiLight Condensed", "DIN Condensed", "Ubuntu Condensed", "Liberation Sans Narrow"])
        title_font.setPointSize(28)
        title_font.setBold(False)
        title_font.setStyleStrategy(QFont.PreferDefault)
        title_lbl.setFont(title_font)
        hdr.addWidget(title_lbl)

        sparkle_lbl = QLabel()
        sparkle_lbl.setPixmap(_make_sparkle_pixmap(34))
        sparkle_lbl.setAlignment(Qt.AlignVCenter)
        hdr.addWidget(sparkle_lbl)
        hdr.addStretch()

        self.progressBar = QProgressBar()
        self.progressBar.setFixedWidth(300)
        self.progressBar.setValue(0)
        self.progressBar.setFormat("Ready")
        hdr.addWidget(self.progressBar)
        root.addLayout(hdr)

        # Main 2-column split
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(10)

        # Left Card: Queue + Output Folder + Log
        left_card = QFrame()
        left_card.setObjectName("card")
        left_lay = QVBoxLayout(left_card)
        left_lay.setContentsMargins(16, 16, 16, 16)
        left_lay.setSpacing(12)

        q_top = QHBoxLayout()
        q_lbl = QLabel("QUEUE")
        q_lbl.setObjectName("sectionHeader")
        q_top.addWidget(q_lbl)
        q_top.addStretch()
        self.countLbl = QLabel("0 files")
        self.countLbl.setObjectName("subtitle")
        q_top.addWidget(self.countLbl)
        left_lay.addLayout(q_top)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.addFilesBtn = QPushButton(" Add Files")
        self.addFilesBtn.setObjectName("addFilesBtn")
        self.addFilesBtn.setToolTip("Add audio files (Ctrl+O)")
        self.addFilesBtn.setIcon(qta.icon("mdi.music-box", color="#ffffff"))
        self.addFilesBtn.clicked.connect(self._on_add_files)

        self.addFolderBtn = QPushButton(" Folder")
        self.addFolderBtn.setObjectName("addFolderBtn")
        self.addFolderBtn.setToolTip("Add folder (Ctrl+Shift+O)")
        self.addFolderBtn.setIcon(qta.icon("mdi.folder-music", color="#ffffff"))
        self.addFolderBtn.clicked.connect(self._on_add_folder)

        self.removeBtn = QPushButton(" Remove")
        self.removeBtn.setToolTip("Remove selected (Delete)")
        self.removeBtn.setIcon(qta.icon("mdi.delete-outline", color="#f8fafc"))
        self.removeBtn.clicked.connect(self._on_remove_selected)

        self.clearBtn = QPushButton(" Reset")
        self.clearBtn.setObjectName("dangerBtn")
        self.clearBtn.setIcon(qta.icon("mdi.restart", color="#ffffff"))
        self.clearBtn.clicked.connect(self._on_clear_queue)

        for b in (self.addFilesBtn, self.addFolderBtn, self.removeBtn, self.clearBtn):
            btn_row.addWidget(b)
        left_lay.addLayout(btn_row)

        queue_container = QWidget()
        self.queueStack = QStackedLayout(queue_container)
        self.queueStack.setStackingMode(QStackedLayout.StackAll)

        self.queueModel = QueueListModel(self)
        self.queueView = DragDropQueueView()
        self.queueView.setModel(self.queueModel)
        self.queueView.pathsDropped.connect(self._scan_paths_async)

        self.emptyOverlay = QLabel("Drop audio files or folders here\n.wav  •  .mp3  •  .flac  •  .ogg  •  .m4a")
        self.emptyOverlay.setObjectName("emptyHint")
        self.emptyOverlay.setAlignment(Qt.AlignCenter)
        self.emptyOverlay.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        self.queueStack.addWidget(self.queueView)
        self.queueStack.addWidget(self.emptyOverlay)
        self.queueStack.setCurrentWidget(self.emptyOverlay)
        left_lay.addWidget(queue_container, stretch=2)

        out_row = QHBoxLayout()
        out_row.setSpacing(10)
        self.outDirBtn = QPushButton(" Set Output Directory")
        self.outDirBtn.setIcon(qta.icon("mdi.folder", color="#f8fafc"))
        self.outDirBtn.clicked.connect(self._on_pick_output_dir)
        self.outDirLbl = QLabel("Same folder as input")
        self.outDirLbl.setObjectName("subtitle")
        self.openOutBtn = QPushButton(" Open")
        self.openOutBtn.setIcon(qta.icon("mdi.open-in-new", color="#f8fafc"))
        self.openOutBtn.clicked.connect(self._on_open_output_dir)
        out_row.addWidget(self.outDirBtn)
        out_row.addWidget(self.outDirLbl, stretch=1)
        out_row.addWidget(self.openOutBtn)
        left_lay.addLayout(out_row)

        log_lbl = QLabel("LOG")
        log_lbl.setObjectName("sectionHeader")
        left_lay.addWidget(log_lbl)

        self.logBox = QTextEdit()
        self.logBox.setObjectName("logBox")
        self.logBox.setReadOnly(True)
        self.logBox.document().setMaximumBlockCount(400)
        self.logBox.setFixedHeight(115)
        left_lay.addWidget(self.logBox)

        splitter.addWidget(left_card)

        # Right Card: Settings & Export
        right_card = QFrame()
        right_card.setObjectName("card")
        right_card.setMinimumWidth(360)
        right_lay = QVBoxLayout(right_card)
        right_lay.setContentsMargins(18, 16, 18, 16)
        right_lay.setSpacing(12)

        s_lbl = QLabel("SETTINGS")
        s_lbl.setObjectName("sectionHeader")
        right_lay.addWidget(s_lbl)

        m_lbl = QLabel("Model")
        m_lbl.setObjectName("fieldLabel")
        right_lay.addWidget(m_lbl)
        self.modelCombo = QComboBox()
        for label, path in MODEL_PROFILES.items():
            self.modelCombo.addItem(label, str(path))
        right_lay.addWidget(self.modelCombo)

        p_lbl = QLabel("Preset")
        p_lbl.setObjectName("fieldLabel")
        right_lay.addWidget(p_lbl)
        self.presetCombo = QComboBox()
        self.presetCombo.addItems(list(PRESETS.keys()) + ["Custom"])
        self.presetCombo.currentTextChanged.connect(self._on_preset_changed)
        right_lay.addWidget(self.presetCombo)

        on_hdr = QHBoxLayout()
        on_title = QLabel("Onset Sensitivity")
        on_title.setObjectName("fieldLabel")
        on_hdr.addWidget(on_title)
        on_hdr.addStretch()
        self.onsetValLbl = QLabel("0.35")
        on_hdr.addWidget(self.onsetValLbl)
        right_lay.addLayout(on_hdr)

        self.onsetSlider = QSlider(Qt.Horizontal)
        self.onsetSlider.setRange(20, 60)
        self.onsetSlider.setValue(35)
        self.onsetSlider.valueChanged.connect(self._on_slider_changed)
        right_lay.addWidget(self.onsetSlider)

        fr_hdr = QHBoxLayout()
        fr_title = QLabel("Note Sustain")
        fr_title.setObjectName("fieldLabel")
        fr_hdr.addWidget(fr_title)
        fr_hdr.addStretch()
        self.frameValLbl = QLabel("0.45")
        fr_hdr.addWidget(self.frameValLbl)
        right_lay.addLayout(fr_hdr)

        self.frameSlider = QSlider(Qt.Horizontal)
        self.frameSlider.setRange(15, 65)
        self.frameSlider.setValue(45)
        self.frameSlider.valueChanged.connect(self._on_slider_changed)
        right_lay.addWidget(self.frameSlider)

        self.cc64Check = QCheckBox("Include Sustain Pedal (CC64)")
        self.cc64Check.setChecked(True)
        right_lay.addWidget(self.cc64Check)

        right_lay.addSpacing(4)
        hw_lbl = QLabel("PERFORMANCE")
        hw_lbl.setObjectName("sectionHeader")
        right_lay.addWidget(hw_lbl)

        d_lbl = QLabel("Device")
        d_lbl.setObjectName("fieldLabel")
        right_lay.addWidget(d_lbl)
        self.deviceCombo = QComboBox()
        for label, key in detect_available_devices():
            self.deviceCombo.addItem(label, key)
        right_lay.addWidget(self.deviceCombo)

        w_lbl = QLabel("Parallel Workers")
        w_lbl.setObjectName("fieldLabel")
        right_lay.addWidget(w_lbl)
        self.workersCombo = QComboBox()
        max_w = max(1, min(8, os.cpu_count() or 4))
        for w in [1, 2, 3, 4, 6, 8]:
            if w <= max_w:
                self.workersCombo.addItem(f"{w} worker" if w == 1 else f"{w} workers", w)
        default_w = min(2, max_w)
        idx_w = self.workersCombo.findData(default_w)
        if idx_w >= 0:
            self.workersCombo.setCurrentIndex(idx_w)
        right_lay.addWidget(self.workersCombo)

        right_lay.addStretch()

        act_row = QHBoxLayout()
        act_row.setSpacing(8)
        self.startBtn = QPushButton(" Export to MIDI")
        self.startBtn.setObjectName("primaryBtn")
        self.startBtn.setToolTip("Start transcription (Ctrl+Return)")
        self.startBtn.setIcon(qta.icon("ph.play-fill", color="#071912"))
        self.startBtn.clicked.connect(self._on_start)

        self.cancelBtn = QPushButton(" Stop")
        self.cancelBtn.setObjectName("dangerBtn")
        self.cancelBtn.setToolTip("Stop active jobs (Esc)")
        self.cancelBtn.setIcon(qta.icon("ph.stop-fill", color="#ffffff"))
        self.cancelBtn.setEnabled(False)
        self.cancelBtn.clicked.connect(self._on_cancel)

        act_row.addWidget(self.startBtn, stretch=1)
        act_row.addWidget(self.cancelBtn)
        right_lay.addLayout(act_row)

        splitter.addWidget(right_card)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        root.addWidget(splitter, stretch=1)

        # Clean Footer
        ftr = QHBoxLayout()
        github_btn = QPushButton(" GitHub")
        github_btn.setIcon(qta.icon("ph.github-logo", color="#f8fafc"))
        github_btn.clicked.connect(lambda: webbrowser.open("https://github.com/HemantKArya/Melodfy"))
        ftr.addWidget(github_btn)
        ftr.addStretch()
        credit = QLabel("By @iamhemantin")
        credit.setObjectName("subtitle")
        ftr.addWidget(credit)
        root.addLayout(ftr)

        # Shortcuts
        QShortcut(QKeySequence("Ctrl+O"), self, self._on_add_files)
        QShortcut(QKeySequence("Ctrl+Shift+O"), self, self._on_add_folder)
        QShortcut(QKeySequence("Ctrl+Return"), self, self._on_start)
        QShortcut(QKeySequence(Qt.Key_Escape), self, self._on_cancel)
        QShortcut(QKeySequence(Qt.Key_Delete), self.queueView, self._on_remove_selected)

    def _log(self, msg: str):
        self.logBox.append(msg)
        sb = self.logBox.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _refresh_queue_ui(self):
        n = self.queueModel.rowCount()
        self.countLbl.setText(f"{n} file" if n == 1 else f"{n} files")
        self.emptyOverlay.setVisible(n == 0)

    def _add_paths(self, paths: list[str]):
        added = self.queueModel.add_paths(paths)
        self._refresh_queue_ui()
        if added:
            self._log(f"Added {added} file(s).")

    def _scan_paths_async(self, targets: list[str]):
        self.progressBar.setFormat("Scanning...")
        scanner = FolderScanWorker(targets)
        scanner.signals.found.connect(self._add_paths)
        scanner.signals.done.connect(lambda _: self.progressBar.setFormat("Ready"))
        self.threadpool.start(scanner)

    def _on_add_files(self):
        exts = " ".join(f"*{e}" for e in SUPPORTED_EXTENSIONS)
        files, _ = QFileDialog.getOpenFileNames(self, "Select Audio Files", filter=f"Audio Files ({exts})")
        if files:
            self._add_paths(files)

    def _on_add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Audio Folder")
        if folder:
            self._scan_paths_async([folder])

    def _on_remove_selected(self):
        rows = [idx.row() for idx in self.queueView.selectionModel().selectedRows()]
        self.queueModel.remove_rows(rows)
        self._refresh_queue_ui()

    def _on_clear_queue(self):
        self.queueModel.clear_all()
        self._refresh_queue_ui()
        self.progressBar.setValue(0)
        self.progressBar.setFormat("Ready")
        self._log("Queue cleared.")

    def _on_pick_output_dir(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if folder:
            self.output_dir = folder
            self.outDirLbl.setText(folder)
            self._log(f"Output directory: {folder}")

    def _on_open_output_dir(self):
        target = self.output_dir
        if not target and self.queueModel.items:
            target = os.path.dirname(self.queueModel.items[0].path)
        if target and os.path.isdir(target):
            webbrowser.open(Path(target).as_uri())

    def _on_preset_changed(self, name: str):
        if name in PRESETS:
            on_th, fr_th = PRESETS[name]
            self.onsetSlider.blockSignals(True)
            self.frameSlider.blockSignals(True)
            self.onsetSlider.setValue(int(round(on_th * 100)))
            self.frameSlider.setValue(int(round(fr_th * 100)))
            self.onsetValLbl.setText(f"{on_th:.2f}")
            self.frameValLbl.setText(f"{fr_th:.2f}")
            self.onsetSlider.blockSignals(False)
            self.frameSlider.blockSignals(False)

    def _on_slider_changed(self):
        on_th = self.onsetSlider.value() / 100.0
        fr_th = self.frameSlider.value() / 100.0
        self.onsetValLbl.setText(f"{on_th:.2f}")
        self.frameValLbl.setText(f"{fr_th:.2f}")
        self.presetCombo.blockSignals(True)
        self.presetCombo.setCurrentText("Custom")
        self.presetCombo.blockSignals(False)

    def _on_start(self):
        if self._is_running:
            return
        pending = [it for it in self.queueModel.items if it.status in (0, 2)]
        if not pending:
            QMessageBox.information(self, "Queue Empty", "Add at least one audio file to export.")
            return

        self.cancel_event.clear()
        self._is_running = True
        self.startBtn.setEnabled(False)
        self.cancelBtn.setEnabled(True)
        self.clearBtn.setEnabled(False)
        self.progressBar.setMaximum(len(pending))
        self.progressBar.setValue(0)
        self.progressBar.setFormat("%p%")

        worker = BatchWorker(
            items=pending,
            output_dir=self.output_dir,
            backbone_path=Path(self.modelCombo.currentData()),
            device_key=self.deviceCombo.currentData(),
            workers=int(self.workersCombo.currentData()),
            onset_th=self.onsetSlider.value() / 100.0,
            frame_th=self.frameSlider.value() / 100.0,
            emit_cc64=self.cc64Check.isChecked(),
            cancel_event=self.cancel_event,
        )
        worker.signals.item_updated.connect(self.queueModel.update_item)
        worker.signals.log_message.connect(self._log)
        worker.signals.progress_updated.connect(self._on_progress)
        worker.signals.finished.connect(self._on_finished)
        self.threadpool.start(worker)

    def _on_cancel(self):
        if self._is_running:
            self.cancel_event.set()
            self.cancelBtn.setEnabled(False)
            self._log("Stopping...")

    def _on_progress(self, done: int, total: int):
        self.progressBar.setMaximum(total)
        self.progressBar.setValue(done)

    def _on_finished(self, ok_count: int, err_count: int):
        self._is_running = False
        self.startBtn.setEnabled(True)
        self.cancelBtn.setEnabled(False)
        self.clearBtn.setEnabled(True)
        self._log(f"Finished: {ok_count} exported, {err_count} failed.")

    def closeEvent(self, event):
        if self._is_running:
            self.cancel_event.set()
            self.threadpool.waitForDone(2000)
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MelodfyApp()
    win.show()
    sys.exit(app.exec())
