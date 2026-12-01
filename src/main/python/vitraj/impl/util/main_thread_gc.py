"""
Runs Python's cyclic garbage collector in the main thread only.

Python starts an automatic collection in the thread that allocates objects at
that time. If a reference cycle holds a Qt object (for example a plugin's
QDialog with a QTimer), the collection then deletes the Qt object in a worker
thread. Qt does not permit this. A QTimer that is deleted in a worker thread
leaves a dangling pointer in the main thread's timer list, and the next timer
event crashes the app in QTimerInfoList::activateTimers().

This module disables the automatic collection. A QTimer in the main thread then
does the same generational collections. It checks once a second, so cyclic
garbage can stay for up to one second. A full collection happens about every
hundredth collection.
"""
from PySide6.QtCore import QTimer

import gc

# Python 3.14 reports 0 as the threshold of the oldest generation, and an
# explicit gc.collect(1) does not increment the count of that generation. So we
# count the collections ourselves, with the classic CPython ratios.
_MIN_OLDER_THRESHOLD = 10

class MainThreadGarbageCollector:
	def __init__(self, gc_module=gc, interval_ms=1000):
		self._gc = gc_module
		self._interval_ms = interval_ms
		self._timer = None
		self._was_enabled = True
		self._num_collections = [0, 0]
	def start(self):
		"""Call this from the main thread, after the QApplication exists."""
		self._was_enabled = self._gc.isenabled()
		self._gc.disable()
		self._timer = QTimer()
		self._timer.timeout.connect(self.collect_if_due)
		self._timer.start(self._interval_ms)
	def stop(self):
		if self._timer is not None:
			self._timer.stop()
			self._timer = None
		if self._was_enabled:
			self._gc.enable()
	def collect_if_due(self):
		"""Return the collected generation, or None."""
		threshold = self._gc.get_threshold()
		if self._gc.get_count()[0] <= threshold[0]:
			return None
		generation = self._get_generation_to_collect(threshold)
		self._gc.collect(generation)
		return generation
	def _get_generation_to_collect(self, threshold):
		for generation in (0, 1):
			older_threshold = max(threshold[generation + 1], _MIN_OLDER_THRESHOLD)
			self._num_collections[generation] += 1
			if self._num_collections[generation] < older_threshold:
				return generation
			self._num_collections[generation] = 0
		return 2

def start():
	result = MainThreadGarbageCollector()
	result.start()
	return result
