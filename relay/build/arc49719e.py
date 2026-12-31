def macro(n,text):return f'\x1b&f{n}Y\x1b&f0X'+text+'\x1b&f1X'
do='\x1b&f2X';call='\x1b&f3X';line='\x1b&k2G'
def enc(s):
 assert s.endswith('\n') and all(32<=ord(c)<=126 or c=='\n' for c in set(s))
 return line+macro(1,s[:-1])+do+'\n'
wrap={'pcl5hp19':enc}
labels={'pcl5hp19':['PCL','HP PCL 5 macro machine and line control / CPython WASI']}
controls=[(macro(2,'ab')+call+do,'abab'),(macro(3,line+'A')+call+'\nB','A\n B'),(macro(3,line+'A')+do+'\nB','A\nB'),(macro(1,'Q')+macro(2,'\x1b&f1Y'+do+do)+call,'QQ')]
reject=macro(1,'Z')+'\x1b&f8X'+call
def register(reg):reg('pcl5hp19','python',['-B','/tools/arc49719e/main.py'],controls,'www.hp.com/ctg/Manual/bpl13210.pdf')
