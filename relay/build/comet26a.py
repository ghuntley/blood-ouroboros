import re
from json import dumps
def easylanguage(s):
 assert s.endswith('\n')
 return 'Print("'+s[:-1].replace('"','",DoubleQuote,"').replace('\n','",RightStr(NewLine,1),"')+'");\n'
def sr(s):
 assert s.endswith('\n')
 return 'resource main()\nwrite('+dumps(s[:-1],ensure_ascii=False)+');\nend main\n'
def clean(s):
 pieces=re.split(r"(\\{16,})",s)
 values=[f"(createArray {len(value)} '\\\\')" if i%2 else dumps(value,ensure_ascii=False) for i,value in enumerate(pieces)]
 return 'module Relay\nimport StdEnv\nStart = '+" +++ ".join(values)+'\n' 
wrap={'easylanguage':easylanguage,'sr':sr,'clean':clean}
labels={'easylanguage':['EasyLanguage','EasyLanguage scalar statements / QuickJS'],'sr':['SR','Synchronizing Resources sequential subset / QuickJS'],'clean':['Concurrent Clean','Concurrent Clean pure expression subset / QuickJS']}
tests={'easylanguage':[('Variables: x(0); x = 6; Print(x*7:0:0);','42\n'),('Print(UpperStr(RightStr("four",2)), NumToStr(3.25,2));','UR3.25\n'),('Print("Hi", DoubleQuote);','Hi"\n')],
'sr':[('resource main()\nvar x : int; x := 6; write(x*7);\nend main','42\n'),('resource main()\nwrites("n=" || string(max(2,9)));\nend main','n=9'),('resource main()\nwrite(abs(-5)+2);\nend main','7\n')],
'clean':[('module Calc\nimport StdEnv\nStart = let x = 7 in x*6','42'),('module Words\nimport StdEnv\nStart = "n=" +++ toString (size "abc")','n=3'),('module Choice\nimport StdEnv\nStart = if (2>1) "yes" "no"','yes')]}
def register(reg):
 for k,ref in [('easylanguage','help.tradestation.com/10_00/eng/tsdevhelp/elword/word/print_reserved_word_.htm'),('sr','www2.cs.arizona.edu/sr/'),('clean','clean.cs.ru.nl/download/papers/cleanbook/CleanBookI.pdf')]:
  reg(k,'qjs',['--std','--script','/tools/comet26a.js',k],tests[k],ref)
