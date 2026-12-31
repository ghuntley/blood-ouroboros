import json
def obj(body,attrs='',other=''):
 return ('feature runner\ninterface:\nimplementation:\nWorker root = Worker.Create();\nclass Worker ::=\n'+attrs+'\nmethods:\nvoid init() { '+body+' }\n'+other+'\nend class Worker\nend feature runner\n')
def emit(s):
 assert s.isascii() and '\0' not in s
 return obj('send deliver() to $self;',other='void deliver() { printf("%s", '+json.dumps(s)+'); }')
wrap={'meld58040':emit}
labels={'meld58040':['MeldC','Feature, object creation and queued self messages / CPython WASI']}
cases=[(obj('x = 6; $self.times(7);','int x;','void times(int y) { printf("%d", x*y); }'),'42'),(obj('send say(1) to $self; printf("A");',other='void say(int k) { printf("%d", k); }'),'A1'),(obj('send show() to $self; n += 2;','int n = 8;','void show() { printf("%d", n); }'),'10'),(emit('abc "Hi!"\n'),'abc "Hi!"\n')]
bad=[obj('send missing() to $self;'),obj('x = 0;'),obj('$self.foo();',other='void foo(int a) { printf("%d", a); }')]
def register(reg):reg('meld58040','python',['-B','/tools/sky58040c/main.py'],cases,'manualzilla.com/doc/5741811/navigating-the-meldc---academic-commons')
