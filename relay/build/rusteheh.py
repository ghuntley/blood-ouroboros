def eheh(s):
 assert '"' not in s
 return '"'+s+'"\n'
wrap={'eheh':eheh}
labels={'eheh':['Eheh','adia-dev/eheh-lang']}
def register(reg):
 reg('eheh','rusteheh',[],[
 ('6 * 7\n','42'),
 ('(7 + 2) * 3\n','27'),
 (eheh('a\\b\n世界\n'),'a\\b\n世界\n')
 ],'github.com/adia-dev/eheh-lang')
