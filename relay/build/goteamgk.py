from goteaml import line
from json import dumps
def doglang(s):
 assert '"' not in s and '\n' not in line(s)
 return 'bark("'+line(s)+'");\n'
def taipan(s):
 assert '~TP~' not in s and '~TA~' not in s
 t=dumps(line(s).replace('"','~TP~').replace("'",'~TA~'),ensure_ascii=False)[1:-1]
 return "import string show(string.replace(string.replace('"+t+"','~TP~',chr(34)),'~TA~',chr(39)))\n"
wrap={'doglang':doglang,'taipan':taipan}
labels={'doglang':['DogLang (Pallavrai)','Pallavrai/Doglang'],'taipan':['Taipan','peeyushcodes/taipan']}
def register(reg):
 for n,f,t in [('doglang','d','n=6; bark(n*7);'),('taipan','t','let n = 6\nshow(n*7)')]:
  reg(n,'python',['-B','/tools/goteamgk/'+f+'.py'],[(t,'42\n'),(wrap[n]('a b\n'),'a b\n')],'github.com/'+labels[n][1])
