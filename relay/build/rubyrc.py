def scratchstack(s):
 assert ' '.join(s.split())+'\n'==s and '"' not in s.split()
 return '" '+s[:-1]+' " print\n'
wrap={'scratchstack':scratchstack}
labels={'scratchstack':['Scratch (Martin Nyaga)','Martin-Nyaga/scratch']}
def register(reg):
 reg('scratchstack','ruby',['--disable-gems','/tools/rubyrc/stack.rb'],[('6 7 * print','42\n'),('var x 5 x assign x fetch 4 * print','20\n'),('" Hello world " print','Hello world\n')],'github.com/Martin-Nyaga/scratch')
