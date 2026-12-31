import json
M=""":- module relay.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, string.
main(!IO) :-
    """
def mercury(s):return M+'io.write_string('+json.dumps(s,ensure_ascii=False)+', !IO).\n'
D='%dw 2.0\noutput text/plain\n'
def dataweave(s):return D+'---\n'+json.dumps(s,ensure_ascii=False).replace('$',r'\u0024')+'\n'
wrap={'mercury':mercury,'dataweave':dataweave}
labels={'mercury':['Mercury','Deterministic main goals / Python WASI'],'dataweave':['DataWeave','DataWeave 2 text expressions / Python WASI']}
controls={
 'mercury':[(M+'N = 6 * 7, io.write_int(N + 1, !IO), io.nl(!IO).','43\n'),(M+'A = "abc", B = A ++ "!", io.write_string(B, !IO), io.write_int(string.length(B), !IO).','abc!4'),(mercury('A\n"\\'), 'A\n"\\')],
 'dataweave':[(D+'var first = "banana"\n---\nupper(first) ++ " " ++ (sizeOf(first) as String)','BANANA 6'),(D+'var x = 5\n---\nif (x > 3) lower("YES") else "no"','yes'),(dataweave('A\n"\\$'), 'A\n"\\$')]}
def register(reg):
 for name,ref in [('mercury','github.com/Mercury-Language/mercury/blob/master/samples/hello.m'),('dataweave','docs.mulesoft.com/dataweave/latest/dataweave-formats-text')]:
  reg(name,'python',['-B','/tools/atlas32a/'+name+'.py'],controls[name],ref)
