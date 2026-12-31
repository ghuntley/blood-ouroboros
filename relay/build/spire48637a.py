import re,json
def quote(s):
 return json.dumps(s,ensure_ascii=False)
def gemini(s):
 return 'func main() do\n'+'\n'.join('print '+quote(w) for w in re.split(r'(?<=\$)(?=\{)',s))+'\nend\n'
def rlab(s):return 'printf("%s", '+quote(s)+');\n'
def lines(s,a,b):
 assert s.endswith('\n') and '\r' not in s
 return ''.join(a+x.replace("'","''")+b+'\n' for x in s[:-1].split('\n'))
def cl(s):return 'PGM\n'+lines(s,"SNDPGMMSG MSG('","')")+'ENDPGM\n'
def lansa(s):return lines(s,"MESSAGE MSGTXT('","')")
def spss(s):return lines(s,"ECHO '","'.")
def kepler(s):
 return re.sub(r'[!:?;^u~\n]',lambda m:'u'+m[0],s)+'\n'
wrap={'gemini37':gemini,'rlab37':rlab,'ibmicl37':cl,'lansa37':lansa,'spss37':spss,'kepler37':kepler}
data={
 'gemini37':('Gemini','Lexical bindings, inclusive range loops, interpolation and arithmetic','esolangs.org/wiki/Gemini',[
 ('func main() do\nlet n = 7\nprint n * 6\nend','42'),
 ('func main() do\nvar n = 1\nfor (i in range(1, 5)) do\nn *= i\nend\nprintln "result: ${n}"\nend','result: 120\n'),
 ('func main() do\nlet n = 2 + 3 * 5\nprint "${n}!"\nend','17!')],'func main() do\nprint x\nend'),
 'rlab37':('RLaB','Scalar computation, matrix indexing and formatted printing','fossies.org/linux/misc/rlab/rlab-3.1.4.2-b.src.tgz/rlab-3.1.4-gcc/doc/help/printf',[
 ('x=7; printf("%i", x*6);','42'),
 ('a=[1,2;3,4]; printf("%i", a[1;0]+a[0;1]);','5'),
 ('x=13; printf("%.2f", x/4);','3.25')],'printf("%i", missing);'),
 'ibmicl37':('IBM i Control Language','CL program messages, declarations, concatenation and variable changes','pldb.io/concepts/ibm-i-control-language.html',[
 ("PGM\nDCL VAR(&A) TYPE(*CHAR) LEN(2) VALUE('AB')\nSNDPGMMSG MSG('x' || &A)\nENDPGM",'xAB\n'),
 ("PGM\nDCL VAR(&C) TYPE(*CHAR) LEN(3)\nCHGVAR VAR(&C) VALUE('Z')\nSNDPGMMSG MSG(&C || '0')\nENDPGM",'Z  0\n'),
 ("PGM\nSNDPGMMSG MSG('x''y')\nENDPGM","x'y\n")],"PGM\nSNDPGMMSG MSG(&UNSET)\nENDPGM"),
 'lansa37':('LANSA','RDML repository fields, predicates and messages','docs.lansa.com/16/en/Lansa015/Content/lansa/CASE_E.htm',[
 ("CHANGE FIELD(#X) TO(ADM)\nIF COND('#X = ADM')\nMESSAGE MSGTXT('yes')\nELSE\nMESSAGE MSGTXT('no')\nENDIF",'yes\n'),
 ("CHANGE FIELD(#X) TO(8)\nIF COND('#X > 9')\nMESSAGE MSGTXT('big')\nELSE\nMESSAGE MSGTXT('small')\nENDIF",'small\n'),
 ("CHANGE FIELD(#I) TO(7)\nIF COND('#I < 8')\nMESSAGE MSGTXT('ok')\nENDIF",'ok\n')],"MESSAGE MSGTXT(x)"),
 'spss37':('SPSS','Command syntax with ECHO and single-case INPUT PROGRAM transformations','www.ibm.com/docs/en/SSLVMB_31.0.0/pdf/IBM_SPSS_Statistics_Command_Syntax_Reference.pdf',[
 ("INPUT PROGRAM.\nCOMPUTE x=6*7.\nEND CASE.\nEND FILE.\nEND INPUT PROGRAM.\nPRINT /x (F3.0).\nEXECUTE.",' 42\n'),
 ("INPUT PROGRAM.\nCOMPUTE q=2.\nCOMPUTE x=q+3.\nEND CASE.\nEND FILE.\nEND INPUT PROGRAM.\nPRINT /x (F1.0).\nEXECUTE.",'5\n'),
 ("ECHO 'cow' + 'bell'.",'cowbell\n')],'ECHO 3.'),
 'kepler37':('Kepler','Deque operations, quoting and reverse triples','esolangs.org/wiki/Kepler',[
 ('^zyx','xyz'),('!x!yb~','byx'),('!Q:R?~','R'),('uHW','Hello, world!')],'?')
}
labels={k:[n,d+' / CPython WASI'] for k,(n,d,*_) in data.items()}
def register(reg):
 for k,(name,d,r,t,b) in data.items():
  reg(k,'python',['-B','/tools/spire48637a/guest.py',k],t,r)
