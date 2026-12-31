def encode(s):
 assert s[0]==s[-1]=='"' and '"' not in s[1:-1] and not set('()\n\\')&set(s)
 return 'sum@split('+s+')'
def under(s):
 assert s.startswith('sum@split("') and s.endswith('")') and not set('()\\')&set(s[11:-2])
 return 'Underload<(('+s.replace('<',r'\<').replace('>',r'\>')+')S)S> => Underload ->'
controls=[('sum@rev@split("stressed")','"desserts"'),('size("Alphabet")','8'),('mul(6 add(3 4))','42'),('sum@split("Quoted text")','"Quoted text"')]
bad='sum@rev(19)'
# registered
wrap={'quirl23':encode}
labels={'quirl23':['Quirl','Quirl function composition, character sequences and numeric calls subset / CPython WASI']}
def register(reg):reg('quirl23',"python",["-B","/tools/spr52023e.py"],controls,'rosettacode.org/wiki/Reverse_a_string?oldid=423597#Quirl')
