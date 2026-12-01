from vitraj.impl.quicksearch import Quicksearch
from PySide6.QtCore import QEvent, QTimer, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication, QMainWindow
from unittest import TestCase

import gc

_app = QApplication.instance() or QApplication([])

_CSS = {
	'title': {'font-size_pts': 12, 'color': '#000', 'highlight': {'color': '#f00'}},
	'hint': {'font-size_pts': 10, 'color': '#000'},
	'description': {'font-size_pts': 10, 'color': '#000'},
	'border-top-width_px': 0, 'border-bottom-width_px': 0,
	'padding-top_px': 0, 'padding-left_px': 0, 'padding-right_px': 0
}

class QuicksearchTest(TestCase):
	def setUp(self):
		gc.disable()
		self._window = QMainWindow()
	def tearDown(self):
		gc.enable()
		self._window.deleteLater()
	def test_freed_without_cyclic_gc(self):
		# Regression test: after exec(), PySide6 gives the ownership of the
		# dialog to Python. A reference cycle meant that only the cyclic GC
		# freed the dialog, sometimes in a worker thread. Qt then deleted the
		# widget in the wrong thread and the app crashed on Cmd+P.
		dialog = Quicksearch(self._window, _app, _CSS, lambda query: [])
		destroyed = []
		dialog.destroyed.connect(lambda *_: destroyed.append(True))
		QTimer.singleShot(10, dialog.reject)
		dialog.exec()
		del dialog
		self.assertEqual([True], destroyed)
	def test_key_press_filter_still_works(self):
		dialog = Quicksearch(
			self._window, _app, _CSS, lambda query: [],
			get_tab_completion=lambda query, item: 'completed'
		)
		dialog._update_items('')
		event = QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.NoModifier)
		dialog._query.keyPressEvent(event)
		self.assertEqual('completed', dialog._query.text())
