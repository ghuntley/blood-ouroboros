def ikeasharp(s):
 assert s.endswith('\n') and 'BEHÅLLARE' not in s
 escaped = s[:-1].replace('\\','\\\\').replace('"','\\x22').replace('#','\\#').replace('\n','\\n').replace('\r','\\r')
 return 'TÄRNÖ BEHÅLLARE'+escaped+'BEHÅLLARE\n'
wrap={'ikeasharp':ikeasharp}
labels={'ikeasharp':['Ikea#','takebackfr/ikea-sharp']}
def register(reg):
 reg('ikeasharp','ruby',['--disable-gems','/tools/rubyrj/main.rb'],[('TÄRNÖ 6 * 7\n','42\n'),('TÄRNÖ BEHÅLLAREabcBEHÅLLARE + BEHÅLLARExyzBEHÅLLARE\n','abcxyz\n'),(ikeasharp('a"b\\c#{4}🐍\nd\n'),'a"b\\c#{4}🐍\nd\n')],'github.com/takebackfr/ikea-sharp')
