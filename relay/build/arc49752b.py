import json
def hanzi52(s):return '输出'+json.dumps(s).translate({ord(c):chr(92)+'u%04x'%ord(c) for c in ' ,+-'})
wrap={'hanzi52':hanzi52}
labels={'hanzi52':['漢字','Original postfix stack, variables and counted blocks subset / CPython WASI']}
controls=[('甲7令甲6乘输出','42'),('1 2加3乘输出','9'),('3行事开输出"x"末','xxx'),(hanzi52('ABC x\n'),'ABC x\n')]
negative='2加'
def register(reg):reg('hanzi52','python',['-B','/tools/arc49752b/run.py'],controls,'esolangs.org/wiki/%E6%BC%A2%E5%AD%97')
