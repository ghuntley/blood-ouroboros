"""Repeatable discriminators for pairs that accepted all four examples identically."""
from test import run
for program, outputs in [
 ('"42"+1',{'aster':b'421','survey':b'43'}),
 ('print(1==true)',{'js':b'true\n','tel':b'false\n'}),
]:
 for lang,want in outputs.items():
  got=run(lang,program.encode())
  if got!=want:raise ValueError((lang,program,want,got))
  print('PASS',lang,repr(program),repr(got))
