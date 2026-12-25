"""Full-screen window of a running session (interface.md, "Pendant une session")."""

import time
from enum import Enum, auto

from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout

from selfjnd.ui.pixels import draw_centered, physical_size, plate_image
from selfjnd.ui.tasks import BackgroundTask

Key = Qt.Key
ANSWER_KEYS = {
    Key.Key_Up: "up", Key.Key_8: "up", Key.Key_Z: "up",
    Key.Key_Down: "down", Key.Key_2: "down", Key.Key_S: "down",
    Key.Key_Left: "left", Key.Key_4: "left", Key.Key_Q: "left",
    Key.Key_Right: "right", Key.Key_6: "right", Key.Key_D: "right",
}

TEXT_WIDTH = 640  # logical pixels
DISCREET_LIGHT = 0.75  # light of the discreet texts, relative to the reference

INSTRUCTIONS = """
<h2>Instructions</h2>
<p>First, the whole screen shows the reference color for {duration:g} seconds. Keep looking
at it: your eyes must adapt.</p>
<p>Then plates made of dots appear. In each plate, one quarter of a ring has a slightly
different color. Tell where it is:</p>
<p align='center'><b>up, down, left or right</b><br>
with the arrow keys, or 8 2 4 6, or Z S Q D</p>
<p>Ignore the brightness of the dots: it varies at random. Many plates are very difficult on
purpose. If you do not know, answer at random. The plate disappears after {display:g} seconds,
but you can still answer.</p>
<p>Stay about {distance:g} cm from the screen. You can stop at any time with Escape: your
answers are kept and you can continue later.</p>
"""

class Phase(Enum):
    INSTRUCTIONS = auto()
    BLANK = auto()  # reference color only: adaptation or between two plates
    PLATE = auto()
    WAITING = auto()  # the plate is gone, the answer is still expected

class SessionWindow(QDialog):
    problem = Signal(str)

    def __init__(self, database, session_id, engine):
        super().__init__(None, Qt.WindowType.Window)
        self._database = database
        self._session_id = session_id
        self._engine = engine
        trials = database.trials(session_id)
        self._answer_count = sum(trial.is_answered for trial in trials)
        # The number of an abandoned trial is never used again.
        self._next_n = max((trial.n for trial in trials), default=0) + 1
        self._phase = Phase.INSTRUCTIONS
        self._task = None
        self._trial = None  # current trial and its image
        self._image = None
        self._shown_at = None  # t_on, None until the plate is painted
        self._earliest_onset = 0.0
        self._onset_timer = self._single_shot(self._show_plate)
        self._display_timer = self._single_shot(self._hide_plate)
        self.setWindowTitle(f"Session {database.element(session_id).name}")
        self._build_instructions()
        self.setWindowState(Qt.WindowState.WindowFullScreen)

    def _single_shot(self, action):
        timer = QTimer(self, singleShot=True, timerType=Qt.TimerType.PreciseTimer)
        timer.timeout.connect(action)
        return timer

    def _build_instructions(self):
        settings = self._engine.settings
        self._instructions = QLabel(INSTRUCTIONS.format(
            duration=settings.adaptation_duration, display=settings.max_display_duration,
            distance=self._engine.values["distance"]))
        self._instructions.setWordWrap(True)
        self._instructions.setFixedWidth(TEXT_WIDTH)
        self._instructions.setMinimumHeight(self._instructions.heightForWidth(TEXT_WIDTH))
        self._start_button = QPushButton("Start (Enter)")
        self._start_button.setDefault(True)
        self._start_button.clicked.connect(self._start_adaptation)
        layout = QVBoxLayout(self)
        layout.addStretch(1)
        for widget in (self._instructions, self._start_button):
            layout.addWidget(widget, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch(1)

    # Course of the session

    def _start_adaptation(self):
        if self._phase != Phase.INSTRUCTIONS:
            return
        if not self._plate_fits():
            self._stop_with_problem("The plate is larger than the screen. Check the "
                                    "resolution and the viewing distance.")
            return
        self._instructions.hide()
        self._start_button.hide()
        self.setCursor(Qt.CursorShape.BlankCursor)
        self.setFocus()
        self._phase = Phase.BLANK
        self.update()
        answers = self._database.answers(self._session_id)
        self._prepare_next(lambda: self._engine.start(answers),
                           self._engine.settings.adaptation_duration)

    def _plate_fits(self):
        settings = self._engine.settings
        diameter = settings.disk_diameter + 2 * settings.border_width
        return diameter * self._engine.pixels_per_degree() <= min(physical_size(self))

    def _prepare_next(self, inference_step, minimum_delay):
        """Compute the next plate, shown after minimum_delay seconds or later."""
        self._earliest_onset = time.monotonic() + minimum_delay
        n = self._next_n

        def compute():
            diagnostics = inference_step()
            trial = self._engine.prepare_trial(n)
            image = plate_image(trial.plate, self._engine.pixels_per_degree())
            return diagnostics, trial, image

        self._task = BackgroundTask(compute, self)
        self._task.succeeded.connect(self._on_ready)
        self._task.failed.connect(self._on_failure)
        self._task.start()

    def _on_failure(self, error):
        if self._task is not None:
            self._stop_with_problem(str(error))

    def _on_ready(self, result):
        if self._task is None:  # the window was closed during the computation
            return
        diagnostics, trial, image = result
        if diagnostics is not None:
            self._database.record_online_diagnostics(
                self._session_id, self._trial.n, *diagnostics)
        self._trial, self._image = trial, image
        remaining = max(0.0, self._earliest_onset - time.monotonic())
        self._onset_timer.start(round(1000 * remaining))

    def _show_plate(self):
        self._phase = Phase.PLATE
        self._shown_at = None
        self.update()

    def _on_first_paint(self):
        """The plate has just been drawn: the trial officially exists."""
        self._display_timer.start(round(1000 * self._engine.settings.max_display_duration))
        self._database.record_shown_trial(
            self._session_id, self._trial.n, self._trial.quadrant, self._trial.probe,
            self._shown_at)
        self._next_n = self._trial.n + 1

    def _hide_plate(self):
        self._phase = Phase.WAITING
        self.update()

    def _answer(self, answer):
        is_correct = answer == self._trial.quadrant
        self._display_timer.stop()
        self._phase = Phase.BLANK
        self.update()
        self._database.record_answer(
            self._session_id, self._trial.n, answer, is_correct, time.time())
        self._answer_count += 1
        rgb = self._trial.probe.rgb
        self._prepare_next(lambda: self._engine.update(rgb, is_correct),
                           self._engine.settings.min_response_onset_interval)

    # End of the session

    def _stop_with_problem(self, text):
        self.problem.emit(text)
        self.reject()

    def reject(self):
        """Escape or closing the window. A shown plate stays recorded as abandoned."""
        self._onset_timer.stop()
        self._display_timer.stop()
        if self._task is not None:
            self._task.wait()
            self._task = None
        super().reject()

    # Events

    def keyPressEvent(self, event):
        answer = ANSWER_KEYS.get(event.key())
        is_expected = self._phase == Phase.WAITING or (
            self._phase == Phase.PLATE and self._shown_at is not None)
        if answer and is_expected and not event.isAutoRepeat():
            self._answer(answer)
        elif not answer:
            super().keyPressEvent(event)  # Escape and Enter

    def paintEvent(self, event):
        if self._phase == Phase.INSTRUCTIONS:
            return
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(*self._reference().tolist()))
        if self._phase == Phase.PLATE:
            draw_centered(painter, self, self._image)
        self._draw_discreet_texts(painter)
        painter.end()
        if self._phase == Phase.PLATE and self._shown_at is None:
            self._shown_at = time.time()
            self._on_first_paint()

    def _reference(self):
        return self._engine.transform.reference_rgb

    def _draw_discreet_texts(self, painter):
        color = self._engine.transform.scale_light(self._reference(), DISCREET_LIGHT)
        painter.setPen(QColor(*color.tolist()))
        area = self.rect().adjusted(20, 20, -20, -20)
        bottom_right = Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight
        painter.drawText(area, bottom_right, f"Answers: {self._answer_count}")
        if self._phase == Phase.WAITING:
            self._draw_reminder(painter, area)

    @staticmethod
    def _draw_reminder(painter, area):
        lower_half = QRect(area.left(), area.center().y(), area.width(), area.height() // 2)
        painter.drawText(lower_half, Qt.AlignmentFlag.AlignCenter,
                         "Please answer, even at random.")
