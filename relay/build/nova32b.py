"""X-ASM code with standard empty storage segments."""
import json
def program(body):
 return ('alloc cs: code, ds: data, ss: stack, bs: buffer\n'
         'buffer seg\ndat rep(8) 0\nbuffer endseg\n'
         'data seg\ndat rep(8) 0\ndata endseg\n'
         'stack seg\ndat rep(128) 0\nstack endseg\n'
         'code seg\nmain:\n'+body+'\next 0\ncode endseg\n')
def encode(s):
 assert s.isascii()
 return program('mov fr, '+json.dumps(s)+'\ndis fr')
wrap={'xasm_pstf':encode}
labels={'xasm_pstf':['X-ASM','PSTF integer and string assembly subset / Python WASI']}
controls=[
 (program('mov fr, 6\nmul fr, 7\nsay fr\nwrt fr'),'42*'),
 (program('mov lr, 3\nagain:\nsay lr\nsub lr, 1\ncmp lr, 0\njne again'),'321'),
 (program('mov fr, 65\npsh fr\nxor fr, 3\nwrt fr\npop fr\nwrt fr'),'BA'),
 (program('mov fr, 5\nshl fr, 3\nadd fr, 2\ncmp fr, 42\njeq ok\nsay 0\nok:\nsay fr'),'42'),
 (program("dcl msg, , 9\nmod msg, 4\nsay msg\ndis 'hello'"),'1hello'),
 (encode('A\\B\n"c,#"'),'A\\B\n"c,#"')]
bad=[program('pop fr'),program('jmp nope'),program('mov fr, 9\ndiv fr, 0'),program('whoops 1'),program('dis "broken')]
def register(reg):reg('xasm_pstf','python',['-B','/tools/nova32b/xasm.py'],controls,'esolangs.org/w/index.php?title=X-ASM&oldid=151580')
