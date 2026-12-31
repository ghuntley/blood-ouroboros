def stackstacks(s):
 assert s.endswith('\n') and "'" not in s and '\\' not in s
 return "main { '"+s[:-1]+"' outa endl }\n"
wrap={'stackstacks':stackstacks}
labels={'stackstacks':['StackStacks','Original nested stacks and functions subset / CPython WASI']}
controls=[('main { 4 { dup outi dec dup test ?loop } }','4321'),('main { "AB" @grow outs } grow { unpack inc pack }','BB'),(stackstacks('Q"uote\n'),'Q"uote\n')]
negative='main { @oops }'
def register(reg):
 reg('stackstacks','python',['-B','/tools/pulse52a/run.py'],controls,'esolangs.org/wiki/StackStacks')
