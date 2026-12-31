"""Independent subsets running as Python WASI programs."""
from pathlib import Path
from runpy import run_path
entries=[run_path(str(Path(__file__).with_suffix('')/(name+'.py'))) for name in ['lxa', 'tcsh', 'deliver', 'django', 'jolf', 'amini', 'aarch64']]
wrap={e['id']:e['wrap'] for e in entries}
labels={e['id']:[e['label'],e['label']+' subset / CPython WASI'] for e in entries}
def register(reg):
 for e in entries:
  ref=e['reference'].removeprefix('https://').removeprefix('http://')
  reg(e['id'],'python',['-B','/tools/tinyseven/'+e['id']+'.py'],e['tests'],ref)
