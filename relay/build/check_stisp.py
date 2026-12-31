"""Compare Stisp token boundaries and all captured groups before and after the lexer change."""
from pathlib import Path
import itertools,re
old=r"\s+|#[^\n]*|(->)|([()\.\[\],=;])|((?:[A-Za-z0-9_]|-(?!>))+)|(.)"
new=old.replace('0-9_]|','0-9_]+|')
path=Path(__file__).resolve().parents[1]/'tools/esohost/esolangs/languages/stisp/interpreter.py'
if new not in path.read_text():raise ValueError('unexpected lexer')
def tokens(pattern,s):
 return [(m.span(),m.groups()) for m in re.finditer(pattern,s,re.DOTALL)]
checked=0
for size in range(6):
 for letters in itertools.product('A1_->#\n .!',repeat=size):
  text=''.join(letters)
  if tokens(old,text)!=tokens(new,text):raise ValueError(text)
  checked+=1
print('PASS Stisp token comparisons',checked)
