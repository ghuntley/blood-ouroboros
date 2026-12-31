def dumps(s):
    octals={c:'\\%03o'%c for c in range(256) if c<32 or c>=127 or c in (34,92)}
    return '"'+s.encode().decode('latin1').translate(octals)+'"'

pre='#include <stdio.h>\n#include <stdlib.h>\n'
def nymph(s):
    return pre+'''class Message {
- char *value = NULL;
+ Message *init(char *text) {
this->value = text;
return this;
}
- void emit() {
printf("%s", this->value);
}
}
int main(void) {
Message *m = Message->init('''+dumps(s)+''');
m->emit();
return 0;
}
'''
counter=pre+'''class Counter {
+ int count = 0;
- int value = 0;
+ Counter *init(int v) {
this->value = v;
Counter->count++;
return this;
}
- int scale(int k) {
return this->value * k;
}
- void add(int delta) {
this->value = this->value + delta;
}
}
int main(void) {
'''
wrap={'nymph':nymph}
labels={'nymph':['Nymph','Class, constructor and object interpreter / Python WASI']}
def register(reg):
    reg('nymph','python',['-B','/tools/atlas56c/run.py'],[
      (counter+'Counter *a = Counter->init(6);\nint value = a->scale(7);\nprintf("%d", value);\nreturn 0;\n}\n','42'),
      (counter+'Counter *a = Counter->init(2);\nCounter *b = Counter->init(7);\na->add(8);\nprintf("%d %d", a->value, b->value);\nreturn 0;\n}\n','10 7'),
      (nymph('Hi "world" π\n'),'Hi "world" π\n')
    ],'github.com/maelswarm/nymph/tree/9d6c0b1b26650f3884e98bd6b54c08a66ac8b8a3')
