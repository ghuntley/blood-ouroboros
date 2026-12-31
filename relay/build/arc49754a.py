import json
def unsight(s):
 assert '»' not in s and len(s.splitlines())==1
 return '«'+s+'»A%A'
def xonovile(s):
 return '⎕ ← “'+s.replace('⎋','⎋⎋').replace('“','⎋“').replace('”','⎋”').replace('\n','⎋n').replace('\r','⎋r')+'”;'
def q(s):return json.dumps(s,ensure_ascii=False)
def beimfab(s):return '<{[print('+q(s)+')][END]}>'
def englishnew(s):return 'Print '+q(s)+' to the screen.'
def libertas(s):return 'toScreen '+q(s)
def egaharjb(s):
 assert '@' not in s
 # Use captures for slash and quote so Akari need not unicode-escape each.
 import re
 r=re.sub(r'["\\$]',lambda m:{'"':'${1}','\\':'${2}','$':r'\$'}[m[0]],s)
 assert '\n' not in r
 return '"" '+q('"\\')+' "(.)(.)" "'+r+'"\n'
wrap={f.__name__:f for f in (unsight,xonovile,egaharjb,libertas,englishnew,beimfab)}
suffix=' to the screen, where a is the given variable from before.'
data={
'unsight':('Unsightreadable',159251,'Named stacks, casts and character motion',[('«2»A:#A«4»A:#A+A%A','6'),('«foo»AA_B%B','foo'),('«9»A:#A«3»A:#A-A%A','6')],'«bad'),
'xonovile':('Xonovile',169008,'Assignments and numeric/string operators',[('n ← 6; ⎕ ← n × 7;','42'),('⎕ ← “a” × 3;','aaa'),('⎕ ← (8 + 2) / 3;','3')],'⎕ ← y;'),
'egaharjb':('Egaharjb',79731,'Nested regex substitution loops',[('"" "aaaa" {"aa" "a"}','a'),('"" "abc" "(a)(bc)" "$2$1"','bca'),('"" "abcab" "ab" "d"','dcab')],'{"a" "b"'),
'libertas':('Libertas',72566,'Named objects and conditional output',[('a "hello" if a = "hello" toScreen "yes"','yes'),('toScren "no" if toScren = "other" toScreen "x"',''),('a "abc" b a toScreen b','abc')],'if Date:Day:Set = "Monday" toScreen "y"'),
'englishnew':('EnglishNEW',189141,'Controlled sentences and subtraction loops',[('Set the variable a to 3.\nLoop until a = 0:\n Print "a"'+suffix+'\n Subtract 1 from a.','321'),('Set the variable a to 8.\nPrint "a-1 bottles"'+suffix,'7 bottles'),('New line.\n2 new lines.','\n'*3)],'Subtract 4 from b.'),
'beimfab':('BadEsolangIMadeForABet',163640,'Single-channel typed variables and arithmetic',[('<{[int(X == 6)][print(X * 7)]}>','42'),('<{[int(X==2)][X--][print(X + " bottle")]}>','1 bottle'),('<{[str(S=="yes")][print(S)][END][print("no")]}>','yes')],'<{[bit(x==3)]}>')}
labels={n:[a,d+' subset / CPython WASI'] for n,(a,r,d,t,b) in data.items()}
def register(reg):
 for n,(a,r,d,t,b) in data.items():
  reg(n,'python',['-B','/tools/arc49754a/'+n+'.py'],t,'esolangs.org/w/index.php?oldid='+str(r))
def zhongwen(s):
 # Keep guillemets opaque while traversing AIV's display literal.
 return '输出'+q(s).replace('«',r'\u00ab').replace('»',r'\u00bb')+'。'
