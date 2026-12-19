from pathlib import Path
import runpy
import sys

sys.argv.append('--settings')
runpy.run_path(str(Path(__file__).with_name('Open Relay.pyw')), run_name='__main__')
