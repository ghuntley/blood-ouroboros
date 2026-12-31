def blur(s):
 assert s.endswith('\n')
 marker='__INSERT_TABLE__'
 left,right=s[:-1].split(marker)
 a,x=left.rsplit(' ',1)
 y,b=right.split(' ',1)
 middle=x+marker+y
 assert '"' not in middle and '\\' not in middle
 def layers(name,t):
  # With --blur 1.0 the average of ! and # is a quote, [ and ] a backslash.
  # Trailing spaces are ignored by history updates, so use tab / 7 for them.
  l=t.replace('"','!').replace('\\','[')
  r=t.replace('"','#').replace('\\',']')
  if t.endswith(' '):
   l=l[:-1]+'\t'
   r=r[:-1]+'7'
  return 'string '+name+'="'+l+'";'+name+'="'+r+'";'
 return 'void blur(){'+layers('a',a)+layers('b',b)+'print(a,"'+middle+'",b);}\n'
wrap={'blur':blur}
labels={'blur':['Blur','choas/blur']}
def register(reg):
 reg('blur','teamrustgb',[],[('void blur(){print(6*7);}','42\n'),('void blur(){string a="a!b";a="a#b";print(a);}','a"b\n'),('void blur(){int x=10;x=20;print(x);}','15\n')],'github.com/choas/blur')
