def unit(s):
 return 'HI EVERYONE\n'+s+'\nGTG SRRY\n'
def everyone(s):
 assert s.endswith('\n') and '\r' not in s
 return unit('\n'.join('UHH SO '+line if line else 'UHH SO' for line in s[:-1].split('\n')))
wrap={'ateveryone':everyone}
labels={'ateveryone':['@everyone','Independent @everyone ordered-store subset / CPython WASI']}
def register(reg):
 reg('ateveryone','python',['-B','/tools/atlas10h/everyone.py'],[
 (unit('@X YOU ARE NOW OFFICIALLY Hel\n@Y YOU ARE NOW OFFICIALLY lo Wo\n@Z YOU ARE NOW OFFICIALLY rld!\n@EVERYONE SPEAK'),'Hello World!\n'),
 (unit('MULT 6 7 @X\n@EVERYONE SPEAK'),'42\n'),
 (unit('@X YOU ARE NOW OFFICIALLY 3\nWHILE @EVERYONE FINALLY IS 3\nSUB @EVERYONE 1 @X\nSTOP POSTING MEMES\nIF @EVERYONE FINALLY IS 2 THEN\nUHH SO yes\nSO IF THAT WASNT TRUE\nUHH SO no\nNOT PAST HERE'),'yes\n'),
 (everyone('a\n  b\n\nc"\\\n'),'a\n  b\n\nc"\\\n')],'esolangs.org/w/index.php?title=@everyone&oldid=163621')
