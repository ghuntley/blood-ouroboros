def quote(s):return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
def line(s):
    assert s.isascii() and s.endswith('\n')
    return s[:-1]
def csharp(s):
    stem='~'
    while stem in s:stem+='~'
    suffix=''
    for i in range(14,-1,-1):
        seq='\\'*(1<<i)
        if seq not in s:continue
        key=stem+chr(65+i)
        s=s.replace(seq,key)
        suffix+='.Replace("'+key+'",new string((char)92,'+str(1<<i)+'))'
    return 'using System; class Program { static void Main() { Console.Write(@"'+s.replace('"','""')+'"'+suffix+'); } }\n'
def tea(s):
    return '$stdout write '+quote(s).replace('\n','\\n')+'\n'
def singular(s):
    return 'print('+quote(line(s))+');\n'
def sqlpl(s):
    return "BEGIN CALL DBMS_OUTPUT.PUT_LINE('"+line(s).replace("'","''")+"'); END\n"
wrap={'csharp':csharp,'tea':tea,'singular':singular,'sqlpl':sqlpl}
labels={'csharp':['C sharp','C# console scalar subset / Python WASI'],
'tea':['Tea','Jorge Franco Nunes Tea command and stream subset / Python WASI'],
'singular':['singular','Singular integer and string subset / Python WASI'],
'sqlpl':['SQLPL','Db2 SQL PL compound statements / Python WASI']}
def cs(body):return 'using System; class C { static void Main() { '+body+' } }'
tests={
'csharp':[(cs('int v=6; Console.WriteLine(v*7);'),'42\n'),
(cs('string s=@"abxab"; Console.Write(s.Replace("ab","Q"));'),'QxQ'),
(cs('Console.Write(new string((char)65,4));'),'AAAA')],
'tea':[('define name "mark"\n$stdout writeln [str-upper $name]\n','MARK\n'),
('$stdout write [str-cat "ab" [str-lower "XY"]]\n','abxy'),
('$stdout write [str-len [str-trim "  yes "]]\n','3')],
'singular':[('string a="ABCDE"; print(a[2,3]+a[1]);','BCDA\n'),
('int x=5; print(2*x+1);','11\n'),('string t="xyz"; print(t[3,3]);','z  \n')],
'sqlpl':[("BEGIN DECLARE a VARCHAR(8); SET a='abc'; CALL DBMS_OUTPUT.PUT_LINE(UPPER(a)||'!'); END","ABC!\n"),
("BEGIN DECLARE x INTEGER; SET x=3*7; CALL DBMS_OUTPUT.PUT_LINE(VARCHAR(x)); END","21\n"),
("BEGIN CALL DBMS_OUTPUT.PUT_LINE(SUBSTR('abcd',2,2)); END","bc\n")]}
negative={'csharp':cs('int v="abc";'),'tea':'$stdout write [nonsense "x"]\n','singular':'int a="abc";','sqlpl':"BEGIN SET missing='x'; END"}
refs={'csharp':'learn.microsoft.com/en-us/dotnet/api/system.string.replace','tea':'github.com/jorgefranconunes/tea','singular':'www.singular.uni-kl.de/Manual/latest/sing_179.htm','sqlpl':'www.ibm.com/docs/en/db2/11.5.x?topic=statements-compound-sql-compiled'}
for n in tests:
    x='He said "I\'m fine"\\\\.\n'
    tests[n].append((wrap[n](x),x))
def register(reg):
    for n in labels:reg(n,'python',['-B','/tools/pulse40a/interp.py',n],tests[n],refs[n])
