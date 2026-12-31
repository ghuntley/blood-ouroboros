def emit(s):
 assert s.isascii() and s.endswith('\n') and '\0' not in s
 v=s[:-1].translate({10:'\\n',9:'\\t',13:'\\r',92:'\\\\',34:'\\"'})
 return 'program Relay\nfunction main()\nSysLib.writeStdout("'+v+'");\nend\nend\n'
def program(s):return 'program Example\nfunction main()\n'+s+'\nend\nend\n'
labels={'egl':['EGL','Enterprise Generation Language structured program subset / CPython WASI']}
wrap={'egl':emit}
def register(reg):
 reg('egl','python',['-B','/tools/orbit38c/egl.py'],[
 (program('row string; for (i int to 3) row = ""; for (j int to i) row += "*"; end SysLib.writeStdout(row); end'), '*\n**\n***\n'),
 (program('n int = 1; for (k int to 5) n = n * k; end SysLib.writeStdout(n);'),'120\n'),
 (program('box string = "Alpha"; box += "Beta"; SysLib.writeStdout(BOX);'),'AlphaBeta\n'),
 (program('sum int; for (k int to 6) sum += k * 2; end SysLib.writeStdout(sum);'),'42\n'),
 (emit('one\n"two"\\\n'),'one\n"two"\\\n')],
 'rosettacode.org/wiki/Category:EGL')
