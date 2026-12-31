import json
def cpp(body):
    return 'using namespace System;\nint main() {\n'+body+'\nreturn 0;\n}\n'
def cppcli(s):
    return cpp('String^ msg = gcnew String('+json.dumps(s)+');\nConsole::Write(msg);')
def cap(body):
    return 'case Main {\nstatic float Main(Integer args[]) {\n'+body+'\n}\n}\n'
def cappuccino(s):
    return cap('Object text = '+json.dumps(s)+';\nSystem.out.print(text);')
def logic(s):
    return ':- use_module(library(clpr)).\n:- initialization(main).\nmain :- '+s+'.\n'
def clpr(s):
    data=s.replace('\\',r'\\').replace("'",r"\'").replace('\n',r'\n').replace('\r',r'\r').replace('\t',r'\t')
    return logic("{X+Y=5,X-Y=1,X=3}, write('"+data+"')")
def teco(s):
    assert s.isascii() and not any(ord(c)<32 and c not in '\n\t\r' for c in set(s))
    return 'I'+s+'\x1bHT\x1b\x1b'
wrap={'clpr':clpr,'cappuccino':cappuccino,'cppcli':cppcli,'teco':teco}
labels={'clpr':['CLP(R)','Single-goal linear equality and projection subset / CPython WASI'],'cappuccino':['Cappuccino','Substituted types, branches and standard output subset / CPython WASI'],'cppcli':['C++/CLI','Managed strings, System console and handles subset / CPython WASI'],'teco':['Text Editor and Corrector','TECO editing, cursor, loops and type-out subset / CPython WASI']}
edge="x\n#'\t\";{}\\"
controls={
'clpr':[(logic('{2*X+Y=11,X-Y=1}, write(X)'),'4.0'),(logic('{X+Y=8,X=2}, write(Y), nl'),'6.0\n'),(logic('{2*X=5}, write(X)'),'2.5'),(clpr(edge),edge)],
'cappuccino':[(cap('int x = 65;\nSystem.out.print(x);'),'A'),(cap('bool n = 6*7;\nclass (n == 42) System.out.println(n);'),'42\n'),(cap('Object word = "X";\nclass (2 == 3) System.out.print("bad");\nSystem.out.print(word + word);'),'XX'),(cappuccino(edge),edge)],
'cppcli':[(cpp('String^ label = gcnew String("abcdef");\nConsole::Write(label->Substring(1,3)->ToUpper());'),'BCD'),(cpp('String^ p = "A";\nString^ q = String::Concat(p,p);\nConsole::WriteLine(q->Length);'),'2\n'),(cpp('String^ s = "Blue";\nConsole::Write(s->ToLower()->Substring(2));'),'ue'),(cppcli(edge),edge)],
'teco':[('@I/abc/JDHT','bc'),('@I/ABC/2R@I/!/HT','A!BC'),('4<@I/ab/>J3DHT','babab'),(teco(edge),edge)]}
negative={'clpr':logic('{X=1,X=2}, write(X)'),'cappuccino':cap('bool x = "foo";\nSystem.out.print(x);'),'cppcli':cpp('String^ x = "A";\nConsole::Write(x->Substring(3));'),'teco':'J4DHT'}
refs={'clpr':'www.swi-prolog.org/pldoc/man?section=clpqr','cappuccino':'esolangs.org/wiki/Cappuccino','cppcli':'learn.microsoft.com/en-us/cpp/windows/string-cpp-component-extensions','teco':'www.copters.com/teco.html'}
def register(reg):
    for n in wrap:reg(n,'python',['-B','/tools/pulse42a.py',n],controls[n],refs[n])
