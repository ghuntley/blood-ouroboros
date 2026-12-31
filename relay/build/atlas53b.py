def logtalk(s):
 q=s.replace('\\','\\\\').replace("'","''").replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return ":- object(relay).\n:- initialization(emit('"+q+"')).\nemit(Text) :- write(Text).\n:- end_object.\n"
wrap={'logtalk':logtalk}
labels={'logtalk':['Logtalk','Original deterministic object and message subset / CPython WASI']}
controls=[(':- object(greeter).\n:- public(greet/1).\ngreet(X) :- write(hello), write(X), nl.\n:- end_object.\n:- object(app).\n:- initialization(greeter::greet(world)).\n:- end_object.\n','helloworld\n'),(':- object(double).\n:- initialization(twice(21)).\ntwice(X) :- Y is X * 2, write(Y).\n:- end_object.\n','42'),(":- object(test).\n:- initialization((write('ab'),nl,write('cd'))).\n:- end_object.\n",'ab\ncd'),(logtalk("A'b\\c\nX"),"A'b\\c\nX")]
def register(reg):
 reg('logtalk','python',['-B','/tools/atlas53b.py'],controls,'github.com/LogtalkDotOrg/logtalk3')
