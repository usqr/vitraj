"""
This module contains the tests that need a running QApplication.

A process can only have one QApplication, and it must be in the main thread.
Other test modules also create it. So QtIT shares the instance: the main thread
runs the Qt event loop, and each test runs in a worker thread. A test calls
run_in_app(...) to run code in the main thread.
"""

from vitraj.impl.util.qt.thread import run_in_thread
from vitraj_integrationtest.impl.model.test___init__ import \
	SortedFileSystemModelAT
from vitraj_integrationtest.impl.util.qt.test_thread import RunInThreadAT
from PySide6.QtWidgets import QApplication
from threading import Thread
from time import sleep
from unittest import TestCase

_app = QApplication.instance() or QApplication([])

class QtIT(TestCase):
	def run(self, result=None):
		run_test = super().run
		thread = Thread(target=run_test, args=(result,))
		thread.start()
		# Do not poll with a QTimer here. It crashed the test process.
		while thread.is_alive():
			_app.processEvents()
			sleep(.001)
		return result
	def run_in_app(self, f, *args, **kwargs):
		return run_in_thread(_app.thread)(f)(*args, **kwargs)

class SortedFileSystemModelIT(SortedFileSystemModelAT, QtIT):
	pass

class RunInThreadIT(RunInThreadAT, QtIT):
	pass
