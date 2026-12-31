import re
def bleepscript(s):
 parts=[]
 for t in re.split(r'("|\\(?=n))',s):
  if not t:continue
  value='chr('+str(ord(t))+')' if t in ('"','\\') else '"'+t.replace('\\','\\\\')+'"'
  parts.append('printf("%s",'+value+');')
 return 'function main() {'+''.join(parts)+'}\n'
wrap={'bleepscript':bleepscript}
labels={'bleepscript':['BleepScript','moefh/bleepscript']}
def register(reg):
 reg('bleepscript','teamrustea',[],[('function main() {printf("%d",6*7);}','42'),('function main() {printf("%s","Hi");}','Hi'),('function main() {printf("%s",chr(34));}','"')],'github.com/moefh/bleepscript')
