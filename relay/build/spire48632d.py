import json
def program(code):
 return '|~~~~~INIT\n===DEF\nstack: 2\nvariable:\n===IPT\n|~~~~~EXEC\n'+code+'\n|~~~~~FINI\n===RES\n===CYC\nrecycle: *\n'
def encode(s):return program('print '+json.dumps(s,ensure_ascii=False))
wrap={'khalzanka':encode}
labels={'khalzanka':['Khalzanka','Two stacks, temporary variables and control flow / Python WASI']}
controls=[(program('let i, 3\nwhile i > 0 do\nprint i\nlet i, i - 1\nend'),'321'),(program('push 7, @1\ntransfer @1, @2\npop @2, a\nprint a * 6'),'42'),(program('let a, 2\nlet b, 9\nswap a, b\nprint a - b'),'7'),(encode('Hi!\n'),'Hi!\n')]
bad=[program('print @1'),program('while 1 do')]
def register(reg):reg('khalzanka','python',['-B','/tools/spire48632d/main.py'],controls,'esolangs.org/w/index.php?title=Khalzanka&oldid=182786')
