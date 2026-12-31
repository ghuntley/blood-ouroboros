import json
def niue(s):
 assert s.endswith('\n') and not any(x.isspace() for x in s[:-1])
 return "'"+s[:-1]+" . newline\n"
def bee(s):
 assert '}' not in s
 return '{'+s+'}.\n'
def ip(s):
 assert '>' not in s
 return '<'+s+'>{@:}\n'
def mess(s):
 return 'def_node(app)[def_emitter(send)['+json.dumps(s)+' !> app;]def_receiver(default)[print(app.default<MSG>);]]\n'
def jez(s):
 assert s.endswith('\n')
 return 'fn main(): Unit = print('+json.dumps(s[:-1]).replace('$',r'\$')+')\n'
def smt(s):
 assert s.endswith('\n') and all(c in '\n\t' or 32<=ord(c)<=126 for c in s)
 return '(echo "'+s[:-1].replace('"','""')+'")\n'
wrap={'niue':niue,'beejazz':bee,'interpreterion':ip,'messo':mess,'jez':jez,'smt27':smt}
labels={k:[v,d+' / CPython WASI'] for k,v,d in [
('niue','Niue','Quotations, dictionary and strings'),('beejazz','BeeJazz','Hex grid, conditions and typed stack'),('interpreterion','Interpreterion','Literal and default metainterpreters with output'),('messo','MESSo','Node messaging with lists and receivers'),('jez','Jez','Integer bindings, conditionals and interpolation'),('smt27','SMT','SMT-LIB Boolean satisfiability and ground terms')]}
refs={'niue':'rosettacode.org/wiki/Category:Niue','beejazz':'esolangs.org/w/index.php?title=BeeJazz&oldid=168576','interpreterion':'esolangs.org/w/index.php?title=Interpreterion&oldid=180718','messo':'esolangs.org/w/index.php?title=MESSo&oldid=19953','jez':'github.com/jez-lang/jez','smt27':'smt-lib.org/language.shtml'}
tests={
'niue':[("[ dup 1 > [ dup 1 - fac * ] when ] 'fac ; 5 fac .","120"),("'abcdefgh 's ; s 1 4 substring . s str-len .","bcd8"),("3 'n ; n 8 + . newline","11\n")],
'beejazz':[('{5}]{8}]+:','13'),('BI{yes}.^2BI{no}.^','yes'),('{67}];{6}]-:','C-6')],
'interpreterion':[('{@:<fallback>{@:}}{}','fallback'),('{{}:<hit>{@:},@:<miss>{@:}}{}','hit'),('{{}:<bad>{@:},@:<ok>{@:}}{@:{}}','ok'),('<ab><cd>{@:}','abcd')],
'messo':[('def_node(a)[def_emitter(e)[{"blue","red"} !> a;]def_receiver(default)[print(a.default<MSG><1>);]]','red'),('def_node(a)[def_emitter(e)["abc" !> a.other;]def_receiver(other)[print(a.other<MSG>);print(a.other<MSG>);]]','abcabc'),('def_node(a)[def_emitter(e)[{"day","night"} !> a;]def_receiver(default)[rotate(a.default<MSG>);print(a.default<MSG><0>);]]','night')],
'jez':[('fn main(): Unit = {\nvl x = 7\nprint("count ${x * 6}")\n}','count 42\n'),('fn main(): Unit = {\nmt n = 2\nn += 3\nprint(if (n > 3) "yes" else "no")\n}','yes\n'),('fn main(): Unit = print(2 + 4 * 3)','14\n')],
'smt27':[('(declare-const x Bool)(assert x)(assert (not x))(check-sat)','unsat\n'),('(declare-const y Bool)(assert (or y false))(check-sat)','sat\n'),('(assert (= (* 6 7) 42))(check-sat)(echo "A""B")','sat\nA"B\n')]}
bad={'niue':'[ dup','beejazz':'{bad','interpreterion':'{foo}','messo':'def_node(m)[]','jez':'fn main(): Unit = print(missing)','smt27':'(assert missing)(check-sat)'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spire48627a/main.py',k],tests[k],refs[k])
