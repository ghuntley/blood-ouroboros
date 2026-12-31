import json
def emit(s):
    return json.dumps(s,ensure_ascii=False)+' print\n'
wrap={'sunnyshell':emit}
labels={'sunnyshell':['SunnyShell','Independent word, block and list evaluator / CPython WASI']}
tests=[
(': double { 2 mul } def 21 double println','42\n'),
('"usage" 83 set { @usage 80 gt } { "high" println } { "low" println } if','high\n'),
('[1 2 3 4] { 2 mod 0 eq } filter { dup mul } map { println } each','4\n16\n'),
('3 { dup 0 gt } { dup print 1 sub } while drop','321'),
(emit('Hello, World!\n"hello"\\n'),'Hello, World!\n"hello"\\n')]
def register(reg):
    reg('sunnyshell','python',['-B','/tools/orbit22b/sunny.py'],tests,'esolangs.org/w/index.php?title=SunnyShell&oldid=188752')
