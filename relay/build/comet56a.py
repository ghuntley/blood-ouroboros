import json
def program(code):
    return 'LIGHTS\nCAMERA\n'+code+'\nACTION\n'
def encode(s):
    assert s.endswith('\n') and '${' not in s
    return program('BOLO '+json.dumps(s[:-1],ensure_ascii=False))
wrap={'amitabhc':encode}
labels={'amitabhc':['AmitabhC','amitabhc npm 4.2.0 / QuickJS WASI']}
controls=[
(program('VIJAY n = 7\nBOLO n * 6'),'42\n'),
(program('VIJAY age = 20\nAGAR age > 18\nBOLO "adult"\nNAHI TOH\nBOLO "minor"\nBAS'),'adult\n'),
(program('NAAM fac(n)\nAGAR n <= 1\nWAPAS 1\nNAHI TOH\nWAPAS n * fac(n - 1)\nBAS\nPURA\nBOLO fac(5)'),'120\n'),
(program('VIJAY n = 5\nBOLO "n=${n}"'),'n=5\n')]
def register(reg):
    reg('amitabhc','qjs',['--std','--script','/tools/comet56a/amitabh.js'],controls,'www.npmjs.com/package/amitabhc/v/4.2.0')
