"""Long computations outside the interface thread."""

from PySide6.QtCore import QThread, Signal

class BackgroundTask(QThread):
    """Run a function in a thread and report its result or its exception."""

    succeeded = Signal(object)
    failed = Signal(object)

    def __init__(self, function, parent=None):
        super().__init__(parent)
        self._function = function

    def run(self):
        try:
            result = self._function()
        except Exception as error:  # reported to the user by the receiver
            self.failed.emit(error)
        else:
            self.succeeded.emit(result)
