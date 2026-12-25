"""Entry point: selects the data folder and opens the main window."""

import argparse
import signal
import sys

from PySide6.QtCore import QStandardPaths
from PySide6.QtWidgets import QApplication

from selfjnd import __version__
from selfjnd.storage.database import Database
from selfjnd.ui import theme
from selfjnd.ui.main_window import MainWindow

def parse_arguments():
    parser = argparse.ArgumentParser(prog="selfjnd", description=__doc__)
    parser.add_argument("--data-dir", help="folder of the local data")
    parser.add_argument("--version", action="version", version=__version__)
    return parser.parse_args()

def default_data_folder():
    """Usual folder of the operating system for application data."""
    location = QStandardPaths.StandardLocation.AppDataLocation
    return QStandardPaths.writableLocation(location)

def main():
    arguments = parse_arguments()
    signal.signal(signal.SIGINT, signal.SIG_DFL)  # Ctrl+C in the terminal
    app = QApplication(sys.argv[:1])
    app.setApplicationName("SelfJND")
    app.setDesktopFileName("selfjnd")
    app.setStyle("Fusion")  # same look on every system

    database = Database(arguments.data_dir or default_data_folder())
    theme.apply(database.preference("color_scheme", theme.DEFAULT))
    window = MainWindow(database)
    window.show()
    status = app.exec()
    database.close()
    return status
