def binks(s):
 assert not any(c in s for c in ['"','}','\\n','\\s','\\t','\\c','\r'])
 return '!"'+s.replace('\n','\\n').replace('\t','\\t')+'"\n'
wrap={'binks':binks}
labels={'binks':['Binks','binks']}
def register(reg):
 reg('binks','teamrustbinks',[],[('let n = 6 * 7\n! n','42'),('! 2 ** 3','8'),('!"Hello\\n"','Hello\n')],'github.com/omrihhh/binks')
def vodka(s):
 assert s.startswith('!"') and s.endswith('"\n') and '"' not in s[2:-2]
 return " '!\"' \""+s[2:-2]+"\" concat '\"' concat print\n"
