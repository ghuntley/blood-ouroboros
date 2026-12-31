from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def tya(s):
 t=line(s)
 assert '\n' not in t and chr(34)*3 not in t
 return 'print(r"""'+t+'""")\n'
wrap={'puppet' :lambda s:'notice('+q(s).replace('$','\\$')+')\n','tya':tya,'brainrot':lambda s:'let_him_cook main() {\n say_my_name('+q(s)+')\n}\n'}
rows=[
 ('puppet','Puppet','go-puppet/puppet','$x = 6\nnotice($x * 7)'),
 ('tya','Tya','komagata/tya','x = 6 * 7\nprint("{x}")'),
 ('brainrot','Brainrot Lang','Tanveer-rajpurohit/brainrot-lang','let_him_cook main() {\n trust_me_bro x = 6\n say_my_name(x*7)\n}')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteambt'+n,[],[(a,'42\n'),(wrap[n]('a"b\\c{hi}$x\n'),'a"b\\c{hi}$x\n')],'github.com/'+url)
def puppet(s):
 t=line(s)
 assert '@@DQP@' not in t
 t=t.replace('"','@@DQP@').replace('\\','\\\\').replace("'","\\'")
 return "notice(regsubst('"+t+"','@@DQP@',sprintf('%c',34),'G'))\n"
wrap['puppet']=puppet
def tya_quoted(s):
 t=line(s)
 assert '@@DQT@' not in t and '\n' not in t
 t=t.replace('"','@@DQT@').replace('\\','\\\\').replace("'","\\'")
 return "print('"+t+"'.replace('@@DQT@', chr(34)))\n"
wrap['tya']=tya_quoted
