def sygil(s):
 assert s.endswith('\n') and '"' not in s and '\x0f' not in s
 return ':x;"'+s[:-1]+'"\n_print<$x>\n'
def tfilang(s):
 assert s.endswith('\n')
 body=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27').replace("(",r"\x28")
 return "idhi data = '"+body+"'\npaadu_gajaala(data)\n"
wrap={'sygil':sygil}
labels={'sygil':['Sygil','thesmollestguy/Sygil']}
def register(reg):
 t="ab'\\\ncd\n"
 reg('sygil','python',['-B','/tools/pyqt2416h/sygilrun.py'],[('_print<42>\n','42\n'),(':x;17\n_print<$x>\n','17\n'),(sygil(t),t)],'github.com/thesmollestguy/Sygil')
