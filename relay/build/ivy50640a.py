D='__INSERT_TABLE__'
class Payload(str):pass
def emit(s):
    return s.translate({i:'@%d|'%i for i in range(128)})
def barrous(s):
    assert s.isascii()
    a=Payload(D.join(emit(p) for p in s.split(D))+'=')
    a.data=s
    return a
def pnid(s):
    assert isinstance(s,Payload) and '"' not in s.data and chr(0) not in s.data
    return '"'+s.data+'"^(p\'@wn;p\'|wnn)\'=w'
def snake(s):
    return "'"+s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"'.\n"
head='''בס"ד
וישב בארץ ישראל:
ויהי עצם ושמו תוכנית נגלה היה ויאמר:
    ויהי מעשה ושמו בראשית לכל־נגלה היה ויקח כתובים כמסדר ושמו מנחות ויאמר:
'''
def codesh(s):
    s=s.removesuffix("\n")
    assert '\n' not in s and ' לאמר ' not in s
    return head+'        ויעש מסוף ל־אמר כי־דבריו יקרא '+s+' לאמר כי־טוב:\n    ויתם:\nויתם:\n'
def push(s):
    return s[::-1].translate({ord(c):'(%d)'%ord(c) for c in set(s)})
end='>><<[<><>><<>><<]>>><<'
def tru(s):
    a=Payload('(0)'+D.join(push(p) for p in reversed(s.split(D)))+end+"\n")
    a.data=s
    return a
def plsql(s):
    data=''.join(c if 32<=ord(c)<127 and c not in 'Z|{}#\'"\\' else 'Z%04X'%ord(c) for c in s.data)
    return "declare s clob := unistr(replace('"+data+"','Z',chr(92))); begin dbms_output.put('(0)'); for i in reverse 1..length(s) loop dbms_output.put(concat(concat('(',ascii(substr(s,i,1))),')')); end loop; dbms_output.put_line(unistr(replace('"+end.replace('<','Z003C').replace('>','Z003E')+"','Z',chr(92)))); end;\n"
wrap=dict(plsql50640=plsql,tru50640=tru,codesh50640=codesh,snake50640=snake,pnid50640=pnid,barrous50640=barrous)
names=['PLSQL','Tru','Codesh (קודש)','Snake Script','PNID','Barrous']
links=['en.wikipedia.org/w/index.php?title=PL/SQL&oldid=1336489564']+['esolangs.org/w/index.php?title='+s for s in ('Tru&oldid=76570','Codesh_(%D7%A7%D7%95%D7%93%D7%A9)&oldid=180597','Snake_Script&oldid=88860','PNID&oldid=52220','Barrous&oldid=143649')]
labels={k:[n,'Independent '+n+' subset / Python WASI'] for k,n in zip(wrap,names)}
tests={
'plsql50640':[("begin dbms_output.put_line(6*7); end;",'42\n'),("declare s clob := 'abc'; begin for i in reverse 1..length(s) loop dbms_output.put(substr(s,i,1)); end loop; end;",'cba'),("begin dbms_output.put_line(concat(chr(65),ascii('B'))); end;",'A66\n')],
'tru50640':[('(40)(2)<<<<><>><>','42'),('(0)(66)(65)'+end,'AB'),('(5)>>><>(1)><><><>><>','5')],
'codesh50640':[(codesh('hello'),'hello\n'),('ויעש מסוף ל־אמר כי־דבריו ויוסף אחד ל־אחד כי־טוב:','2\n'),('ויהי שלם ושמו א ויהי שבע:\nויחלף א ב־ויוסף א ל־אחד:\nויעש מסוף ל־אמר כי־דבריו א כי־טוב:','8\n')],
'snake50640':[('6 7*.','42'),("'ab''cd'++.","abcd"),("4><+.",'8')],
'pnid50640':[('"abc"^(wn)','abc'),("'Aiw",'B'),('ii(nddpd)n;','-4')],
'barrous50640':[('n;40|n+2|#n','42'),('@65|@66','AB'),('x;255|x+2|#x|=|@90','1')]}
bad=dict(zip(wrap,['begin dbms_output.put(unknown); end;','<><>><>','ויעש מסוף ל־אמר כי־דבריו חסר כי־טוב:','+.','(wn','?bad']))
def register(reg):
    for k,link in zip(wrap,links):reg(k,'python',['-B','/tools/ivy50640a/main.py',k],tests[k],link)
