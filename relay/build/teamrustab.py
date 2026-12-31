def shaven(s):
 assert s.endswith('\n')
 quote='"' if '"' not in s else "'"
 assert quote not in s
 return 'say '+quote+s[:-1]+quote+';'
wrap={'shavenscript':shaven}
labels={'shavenscript':['ShavenScript','shavenscript']}
def register(reg):
 reg('shavenscript','teamrustab',[],[('say 6 * 7;','42\n'),('say "Hi";','Hi\n')],'github.com/Shaven-Wickramanayaka/shavenscript')
