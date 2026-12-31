import re
def foxpro(s):
 specials="\n\r']"+('"' if '"""' in s else '')
 pieces=re.split('(['+re.escape(specials)+'])',s)
 return '?? ' + '+'.join('CHR('+str(ord(x))+')' if x in specials else '['+x+']' for x in pieces if x)+'\n'
def avisynth(s):
 assert '"""' not in s and not s.endswith('"')
 return 'payload = """'+s+'"""\nreturn payload\n'
wrap={'avisynth':avisynth,'foxpro':foxpro}
labels={'avisynth':['AviSynth','AviSynth scalar script subset / QuickJS'],'foxpro':['FoxBase/FoxPro','FoxPro command subset / QuickJS']}
tests={'avisynth':[('function Area(int x, int y) {\nreturn x * y\n}\nreturn Area(6,7)','42'),('s = "France"\nreturn UCase(MidStr(s, 2, 3))','RAN'),('return LeftStr("red", 2) + Chr(100)','red')],
'foxpro':[('STORE 6 TO n\nIF n > 5\n?? TRANSFORM(n * 7)\nELSE\n?? "no"\nENDIF','42'),('s = " red "\n?? UPPER(REPLICATE(ALLTRIM(s),2))','REDRED'),('?? "a"\n?? CHR(10) + SUBSTR("dog",2,2)','a\nog')]}
def register(reg):
 for k,ref in [('avisynth','avisynthplus.readthedocs.io/en/latest/avisynthdoc/syntax/syntax_script_variables.html'),('foxpro','www.vfphelp.com/vfp9/_5WN12PCKK.htm')]:
  reg(k,'qjs',['--std','--script','/tools/nova26a.js',k],tests[k],ref)
