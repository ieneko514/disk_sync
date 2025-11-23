#!/usr/bin/env python
import subprocess
from PySide6.QtWidgets import QApplication, QLabel, QProgressBar, QVBoxLayout, QWidget, QMessageBox
from PySide6.QtCore import Qt, QTimer, Slot, QThread, Signal

class SyncThread(QThread):
  commandFinished = Signal()
  commandError = Signal(bytes, int)
  commandLaunchError = Signal(int, str)

  def run(self):
    try:
      res = subprocess.run(['/usr/bin/sync'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as exc:
      self.commandLaunchError.emit(exc.errno, exc.strerror)
    else:
      if res.returncode == 0:
        self.commandFinished.emit()
      else:
        self.commandError.emit(res.stdout, res.returncode)

class DiskSync(QLabel):
  def __init__(self):
    QLabel.__init__(self, '📀 Disk synced successfully!')
    self.resize(300, 100)
    self.setAlignment(Qt.AlignCenter)
    self.__timer = QTimer(interval=2000, singleShot=True)
    self.__timer.timeout.connect(self.__do_close)
    self.__thread = SyncThread(self)
    self.__thread.commandFinished.connect(self.__do_countdown)
    self.__thread.commandError.connect(self.__do_error)
    self.__thread.commandLaunchError.connect(self.__do_cmd_no_launch)

    self.__spinner = QProgressBar()
    self.__spinner.setMaximum(0)
    self.__container = QWidget()
    self.__label = QLabel('🥁 Syncing disk…')
    self.__layout = QVBoxLayout()
    self.__layout.addWidget(self.__label)
    self.__layout.addWidget(self.__spinner)
    self.__container.setLayout(self.__layout)
    self.__container.show()

    self.__thread.start()

  @Slot()
  def __do_close(self):
    self.close()

  @Slot()
  def __do_countdown(self):
    self.show()
    self.__container.close()
    self.__timer.start()

  @Slot(bytes, int)
  def __do_error(self, output: bytes, status: int):
    try:
      pretty = output.decode('utf-8')
      if pretty.strip() == '':
        pretty = '(empty string)'
    except UnicodeDecodeError:
      pretty = f'🌟 DiskSync cannot decode UTF-8 string, original bytes:\n\n{output!r}'
    QMessageBox.warning(self, '⛔ Error!', f'💣️ Command failed with status {status}, message:\n\n{pretty}')
    self.__container.close()

  @Slot(int, str)
  def __do_cmd_no_launch(self, errno: int, strerror: str):
    QMessageBox.critical(self, f'🚫 Failed!', f'💥 Unable to start child process, error number {errno}, message:\n\n{strerror}\n\nThis is usually a configuration mistake or problem with your operating system.')
    self.__container.close()

def main():
  app = QApplication([])
  app.setApplicationDisplayName('DiskSync')
  x = DiskSync()
  app.exec()

main()
