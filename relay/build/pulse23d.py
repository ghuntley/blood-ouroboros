import json,re
def unit(body):
 return '#include <xmtio.h>\nint a[10];\nint main(void) {\n'+body+'\nreturn 0;\n}\n'
def encode(s):
 # Fill the digit array once and format the first digit, when present.
 m=re.search('[0-9]',s)
 if not m:return unit('printf('+json.dumps(s.replace('%','%%'))+');')
 i=m.start()
 fmt=s[:i].replace('%','%%')+'%d'+s[i+1:].replace('%','%%')
 return unit('spawn(0,9) { a[$] = $; }\nprintf('+json.dumps(fmt)+', a['+s[i]+']);')
wrap={'xmtc':encode}
labels={'xmtc':['XMTC','XMTC independent spawn blocks, shared integer arrays and xmtio printf / CPython WASI']}
controls=[(unit('spawn(0,9) { a[$] = $ * $; } printf("%d and %d", a[2], a[7]);'),'4 and 49'),(unit('spawn(1,3) { a[$] = $ + 3; } printf("%d", a[1] + a[2] + a[3]);'),'15'),(unit('spawn(0,9) { a[$] = 2 * $; } spawn(0,9) { a[$] = a[$] + 1; } printf("%d", a[5]);'),'11'),(encode('X 5%% \\ " \n'),'X 5%% \\ " \n')]
def register(reg):
 reg('xmtc','python',['-B','/tools/pulse23d.py'],controls,'www.umiacs.umd.edu/users/vishkin/XMT/manual4xmtc1out-of2.pdf')
