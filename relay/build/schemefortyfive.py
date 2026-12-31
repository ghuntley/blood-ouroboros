def bundle(s):
 assert '\r' not in s and '\0' not in s
 lines=['start']
 for i,row in enumerate(s.split('\n')):
  if i:lines.append('break')
  if row:lines.append('write '+row)
 return '\n'.join(lines+['end'])
wrap={'bundle':bundle}
labels={'bundle':['Bundle (Lanksy)','Scheme line interpreter']}
def register(reg):
 q='start\nrasterize\nthrow res\nend'
 reg('bundle','qjs',['--std','--script','/tools/schemefortyfive/bundle.js'],[
 ('start\ndef x=6\nmul {x},7\nthrow res\nend','42'),
 ('start\ndef x=ok\nif {x}!=ok\nwrite bad\nif {x}=ok\nwritebr good\nend','good\n'),
 ('start\nif {done}!=yes\nloop\ndef done=yes\nwrite X\nend','XX'),
 (q,q),
 (bundle(' a\n\nb {x} '),' a\n\nb {x} ')],
 'esolangs.org/w/index.php?title=Bundle&oldid=132459')
