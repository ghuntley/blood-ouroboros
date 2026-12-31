import re
def dots(s):
 assert s.endswith('\n')
 parts=['.']
 for v in re.findall('[a-zA-Z0-9_ ]+|.',s,re.S):
  parts.append('$_"'+v+'"' if v[0].isalnum() or v[0] in ' _' else '#'+str(ord(v))+'-$_a#')
 assert s.count("__INSERT_TABLE__") == 0 or any("__INSERT_TABLE__" in p for p in parts)
 return '-'.join(parts)+'\n'
def mink(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return '"'+s[:-1].replace('"','"$O\'34\'O"')+'"$O91+O.\n'
wrap={'minko':mink,'asciidots':dots}
labels={'minko':['Minkolang','Minkolang 0.14 / CPython'],'asciidots':['AsciiDots','AsciiDots / CPython']}
def register(reg):
 for k,url,tests in [('minko','elendiastarman/Minkolang',[('67*N.','42 '),('"Hi"OO.','Hi')]),('asciidots','aaronduino/asciidots',[('.-#65-$a#','A\n'),('.-#42-$#','42\n')])]:
  reg(k,'python',['-B','/tools/pyfour/main.py',k],tests,'github.com/'+url)
