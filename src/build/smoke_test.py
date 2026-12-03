"""
Start the frozen app, take a screenshot, and check that the app still runs.
Usage: python smoke_test.py <executable> <screenshot.png>
"""
from PIL import ImageGrab
from subprocess import Popen, TimeoutExpired
from tempfile import TemporaryDirectory

import os
import sys

_SECONDS = 20

def main(executable, screenshot):
	with TemporaryDirectory(ignore_cleanup_errors=True) as home:
		env = dict(os.environ, HOME=home, APPDATA=home)
		process = Popen([executable], env=env)
		try:
			exit_code = process.wait(_SECONDS)
		except TimeoutExpired:
			ImageGrab.grab(xdisplay='' if sys.platform == 'linux' else None) \
				.save(screenshot)
			return 0
		finally:
			process.kill()
			process.wait()
	print('The app stopped with exit code %r.' % exit_code)
	return 1

if __name__ == '__main__':
	sys.exit(main(*sys.argv[1:]))
