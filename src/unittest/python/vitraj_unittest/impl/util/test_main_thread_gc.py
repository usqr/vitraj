from vitraj.impl.util.main_thread_gc import MainThreadGarbageCollector
from vitraj_unittest.qt_wait import qwait
from PySide6.QtWidgets import QApplication
from threading import Thread, current_thread, main_thread
from unittest import TestCase

import gc

# QTimer needs a QApplication:
_app = QApplication.instance() or QApplication([])

class CollectIfDueTest(TestCase):
	def setUp(self):
		self.gc = _FakeGc(threshold=(700, 10, 10))
		self.collector = MainThreadGarbageCollector(self.gc)
	def test_below_threshold(self):
		self.gc.count = 700
		self.assertIsNone(self.collector.collect_if_due())
		self.assertEqual([], self.gc.collected)
	def test_young_generation(self):
		self.gc.count = 701
		self.assertEqual(0, self.collector.collect_if_due())
		self.assertEqual([0], self.gc.collected)
	def test_middle_generation_every_tenth_time(self):
		self._collect_times(10)
		self.assertEqual([0] * 9 + [1], self.gc.collected)
	def test_full_collection_every_hundredth_time(self):
		self._collect_times(100)
		self.assertEqual(2, self.gc.collected[-1])
		self.assertEqual(9, self.gc.collected.count(1))
	def test_threshold_zero_for_old_generation(self):
		# Python 3.14 reports 0 as the threshold of the oldest generation.
		self.gc.threshold = (2000, 10, 0)
		self._collect_times(100)
		self.assertEqual(1, self.gc.collected.count(2))
	def _collect_times(self, num):
		for _ in range(num):
			self.gc.count = self.gc.threshold[0] + 1
			self.collector.collect_if_due()

class MainThreadGarbageCollectorTest(TestCase):
	def setUp(self):
		# `build.py test` disables the automatic collection:
		if not gc.isenabled():
			gc.enable()
			self.addCleanup(gc.disable)
		self.collector = MainThreadGarbageCollector(interval_ms=10)
		self.collector.start()
	def tearDown(self):
		self.collector.stop()
	def test_start_disables_automatic_collection(self):
		self.assertFalse(gc.isenabled())
	def test_stop_enables_automatic_collection(self):
		self.collector.stop()
		self.assertTrue(gc.isenabled())
	def test_stop_keeps_collection_disabled_if_it_was(self):
		self.collector.stop()
		gc.disable()
		try:
			collector = MainThreadGarbageCollector()
			collector.start()
			collector.stop()
			self.assertFalse(gc.isenabled())
		finally:
			gc.enable()
	def test_cycle_dropped_in_worker_is_freed_in_main_thread(self):
		# Regression test: a cycle that holds a Qt widget must not be freed in
		# a worker thread. Qt then deletes the widget in the wrong thread and
		# crashes in QTimerInfoList::activateTimers().
		deleted_in = []
		def make_garbage():
			_Cycle(deleted_in)
			# Without the fix, this starts an automatic collection here:
			_allocate_past_threshold()
		thread = Thread(target=make_garbage)
		thread.start()
		thread.join()
		self.assertEqual([], deleted_in)
		garbage = _allocate_past_threshold()
		qwait(100)
		self.assertEqual([main_thread()], deleted_in)
		del garbage

def _allocate_past_threshold():
	# Only live objects count towards the threshold, so return them:
	return [[] for _ in range(gc.get_threshold()[0] * 2)]

class _Cycle:
	def __init__(self, deleted_in):
		self._deleted_in = deleted_in
		self._self = self
	def __del__(self):
		self._deleted_in.append(current_thread())

class _FakeGc:
	def __init__(self, threshold):
		self.threshold = tuple(threshold)
		self.count = 0
		self.collected = []
	def get_threshold(self):
		return self.threshold
	def get_count(self):
		return self.count, 0, 0
	def collect(self, generation):
		self.collected.append(generation)
		self.count = 0
		return 0
	def disable(self):
		pass
	def enable(self):
		pass
	def isenabled(self):
		return True
