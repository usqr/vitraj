from vitraj.impl.metrics import Metrics, ServerBackend, get_backend
from os.path import exists, join
from tempfile import TemporaryDirectory
from unittest import TestCase

class GetBackendTest(TestCase):
	def test_server(self):
		self.assertIsInstance(get_backend('https://a.b'), ServerBackend)
	def test_no_server_disables_metrics(self):
		with TemporaryDirectory() as tmp_dir:
			json_path = join(tmp_dir, 'Metrics.json')
			metrics = Metrics(json_path, get_backend(''), 'Mac', '1.0')
			metrics.initialize()
			metrics.track('Event')
			self.assertIsNone(metrics.get_user())
			self.assertFalse(exists(json_path))
