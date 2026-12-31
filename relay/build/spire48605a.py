import re
def fb(s):
 assert s.endswith('\n') and '\r' not in s
 return '#APPTYPE CONSOLE\n'+''.join('PRINT "'+line.replace('"','", CHR(34), "')+'"\n' for line in s[:-1].split('\n'))
def imp(s):
 assert s.endswith('\n') and '\r' not in s
 return '%begin\n'+''.join('printstring("'+line.replace('"','""')+'")\nnewline\n' for line in s[:-1].split('\n'))+'%endofprogram\n'
def hal(s):
 assert s.endswith('\n') and '\r' not in s
 return 'ABC: PROGRAM;\n'+''.join("WRITE(6) '"+line.replace("'","''")+"';\n" for line in s[:-1].split('\n'))+'CLOSE ABC;\n'
def para(s):
 return "Out('"+s.replace("'","''")+"')!\n"
def sets(s):
 assert '"' not in s
 return '("'+s+'")\n'
def px(s):
 assert s.isascii()
 rows=[]
 for part in re.findall(r"""[^'"\n\r]+|['"\n\r]""",s):
  if part=='\n':rows.append('WriteLn;')
  elif part in "'\"\r":rows.append('Write(CHR(%d));'%ord(part))
  else:rows.append("WriteString('"+part+"');")
 return 'MODULE text;\nBEGIN\n'+'\n'.join(rows)+'\nEND text.\n'
wrap=dict(fbsl=fb,edinimp=imp,hals05=hal,pararedox=para,setlang=sets,parallaxis=px)
labels={
'fbsl':['FBSL','FBSL console BASIC variables and expressions / CPython WASI'],
'edinimp':['Edinburgh IMP','IMP77 integer, symbol and string output subset / CPython WASI'],
'hals05':['HAL/S','HAL/S integer arithmetic and stream 6 output / CPython WASI'],
'pararedox':['Pararedox','Pararedox variable and successor subset / CPython WASI'],
'setlang':['Setlang','Setlang finite nested concatenation interpreter / CPython WASI'],
'parallaxis':['Parallaxis','Parallaxis III one-dimensional SIMD index reductions / CPython WASI']}
refs=['rosettacode.org/wiki/Category:FBSL','history.dcs.ed.ac.uk/archive/languages/imp77-tmp/abd/imp77.pdf','ibiblio.org/apollo/HAL.html','esolangs.org/wiki/Pararedox','esolangs.org/wiki/Setlang','www.researchgate.net/publication/37683879_Parallaxis-III_User_Manual']
tests={
'fbsl':[('#APPTYPE CONSOLE\nDIM i AS INTEGER\ni = 6 * 7\nPRINT i','42\n'),('#APPTYPE CONSOLE\nPRINT CHR(66), CHR(65);\nPRINT 2+3','BA5\n')],
'edinimp':[('%begin\n%integer a\na=3*7\nwrite(a,4)\n%endofprogram','  21'),('%begin\nprintsymbol(80-15)\nnewline\n%endofprogram','A\n')],
'hals05':[('T: PROGRAM;\nDECLARE N INTEGER;\nN=4**3;\nWRITE(6) N;\nCLOSE T;','64\n'),('S: PROGRAM;\nWRITE(6) 3+2*8;\nCLOSE S;','19\n')],
'pararedox':[("Var(x,5)!Out(Suc(x))!",'6'),("Var(y,Suc.O(0))!Out(Suc.O(y))!",'-2')],
'setlang':[('({"hello ",{X,Y},!})','hello XY!'),('({"AB",{"!",3}})(4)','AB!34')],
'parallaxis':[('MODULE m;\nCONFIGURATION box [2..5];\nBEGIN\nWriteInt(REDUCE.SUM(DIM(box,1)),1);\nEND m.','14'),('MODULE q;\nCONFIGURATION line [2..7];\nBEGIN\nWriteInt(REDUCE.MAX(DIM(line,1)),3);\nWriteLn;\nEND q.','  7\n')]}
def register(reg):
 for k,ref in zip(labels,refs):
  reg(k,'python',['-B','/tools/spire48605a/execute.py',k],tests[k]+[(wrap[k]('a;!b\nline2\n'),'a;!b\nline2\n')],ref)
