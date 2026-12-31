def ghost(s):
 assert s.endswith('\n') and s.isascii()
 s=s[:-1]
 markers='@?%'
 assert not any(m in s for m in markers)
 # Haribote takes verbatim text except for double quotes and backslash-n.
 # Ghost provides numbered scalar literals, replacement and string repetition.
 sizes=(1024,64,1)
 for n,m in zip(sizes,markers):
  s=s.replace(chr(92)*n,m)
 literal="'"+s.replace("'","\\'").replace('"',r'\u{22}').replace('\n',r'\u{a}')+"'"
 for n,m in zip(sizes,markers):
  literal+=".replace('"+m+"','\\\\'.repeat("+str(n)+"))"
 return 'console.log('+literal+');\n'
wrap={'ghost':ghost}
labels={'ghost':['Ghost','ghost-language/ghost']}
def register(reg):
 reg('ghost',"teamrustiz",[],[('enum Mood { Calm, Restless } console.log(Mood.Calm.name);', 'Calm\n'), ('console.log("Hi");', 'Hi\n'), ('console.log("a\\nb");', 'a\nb\n')],'github.com/ghost-language/ghost')
