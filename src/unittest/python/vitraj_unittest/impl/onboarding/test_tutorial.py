from vitraj.impl.util.platform_ import is_windows
from vitraj.impl.onboarding import TourStep
from vitraj.impl.onboarding.tutorial import Tutorial, _get_navigation_steps
from vitraj.impl.util.qt.thread import Executor
from vitraj.url import as_url, basename, dirname, as_human_readable, join
from pathlib import PurePath
from unittest import skipIf, TestCase
from unittest.mock import Mock, patch

class GoToStepTest(TestCase):
	def test_location_changes_after_command(self):
		self._tutorial._curr_step.after_command('GoTo')
		self.assertEqual(self._goto_step, self._tutorial._curr_step_index)
		self._arrive(self._dst_url)
		self.assertEqual(self._goto_step + 1, self._tutorial._curr_step_index)
	def test_location_changes_before_command_ends(self):
		step = self._tutorial._curr_step
		self._arrive(self._dst_url)
		# The command thread can already hold the old step:
		step.after_command('GoTo')
		self.assertEqual(self._goto_step + 1, self._tutorial._curr_step_index)
	def test_other_location(self):
		self._tutorial._curr_step.after_command('GoTo')
		self._arrive(as_url('/other'))
		self.assertEqual(self._goto_step, self._tutorial._curr_step_index)
	def test_closed_tour(self):
		step = self._tutorial._curr_step
		self._tutorial.reject()
		self._pane_widget.get_location.return_value = self._dst_url
		step.after_command('GoTo')
		self.assertEqual(self._goto_step, self._tutorial._curr_step_index)
	def _arrive(self, url):
		self._pane_widget.get_location.return_value = url
		self._tutorial._curr_step.on_location_changed(self._pane_widget)
	def setUp(self):
		# Prevent the need for a QApplication:
		for patcher in (
			patch.object(Executor, '_INSTANCE', Executor(Mock())),
			patch.object(TourStep, 'show'),
		):
			patcher.start()
			self.addCleanup(patcher.stop)
		self._dst_url = as_url('/dst')
		pane = Mock()
		self._pane_widget = pane._widget
		self._pane_widget.get_location.return_value = as_url('/src')
		self._tutorial = \
			Tutorial(False, Mock(), pane, Mock(), Mock(), Mock())
		self._tutorial._dst_url = self._dst_url
		self._tutorial._time_taken = 10
		self._goto_step = next(
			i for i, step in enumerate(self._tutorial._steps)
			if 'GoTo' in step._command_actions.get('after', {})
		)
		self._tutorial._curr_step_index = self._goto_step - 1
		self._tutorial._curr_step = self._tutorial._steps[self._goto_step - 1]
		self._tutorial._before_goto()

class GetNavigationStepsTest(TestCase):
	def test_self(self):
		self._expect([], self._root, self._root)
	def test_sub_dir(self):
		self._expect(
			[('open', basename(dirname(self._root))),
			 ('open', basename(self._root))],
			self._root, dirname(dirname(self._root))
		)
	def test_go_up(self):
		self._expect(
			[('go up', ''), ('open', 'util')],
			join(dirname(self._root), 'util'), self._root
		)
	def test_wrong_scheme(self):
		if is_windows():
			root_drive = PurePath(as_human_readable(self._root)).anchor
		else:
			root_drive = '/'

		self._expect(
			[('go to', root_drive), ('open', 'test')],
			join(as_url(root_drive), 'test'), 'null://'
		)
	@skipIf(not is_windows(), 'Skipping Windows-only test')
	def test_switch_drives(self):
		self._expect(
			[('show drives', ''), ('open', 'D:'), ('open', '64Bit')],
			as_url(r'D:\64Bit'), as_url(r'C:\Users\Michael')
		)
	@skipIf(not is_windows(), 'Skipping Windows-only test')
	def test_start_from_drives(self):
		self._expect(
			[('open', 'D:'), ('open', '64Bit')],
			as_url(r'D:\64Bit'), 'drives://'
		)
	@skipIf(not is_windows(), 'Skipping Windows-only test')
	def test_network_share(self):
		from core.fs.local.windows.drives import DrivesFileSystem
		self._expect(
			[('show drives', ''), ('open', DrivesFileSystem.NETWORK),
			 ('open', 'SERVER'), ('open', 'Folder')],
			as_url(r'\\SERVER\Folder'), as_url(r'C:\Users\Michael')
		)
		self._expect(
			[('open', 'SERVER'), ('open', 'Folder')],
			as_url(r'\\SERVER\Folder'), 'network://'
		)
		# Say the user accidentally opened the wrong server:
		self._expect(
			[('go up', ''), ('open', 'B'), ('open', 'Folder')],
			as_url(r'\\B\Folder'), 'network://A'
		)
	def test_hidden_directory(self):
		dst_url = self._root
		src_url = dirname(dst_url)
		dir_name = basename(dst_url)
		self._expect(
			[('toggle hidden files', dir_name), ('open', dir_name)],
			dst_url, src_url,
			is_hidden=lambda url: True, showing_hidden_files=False
		)
	def setUp(self):
		super().setUp()
		self._root = dirname(as_url(__file__))
	def _expect(self, result, dst_url, src_url, **kwargs):
		actual = _get_navigation_steps(dst_url, src_url, **kwargs)
		self.assertEqual(result, actual)