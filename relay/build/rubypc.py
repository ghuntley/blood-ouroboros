def precious(s):
 assert s.endswith('\n') and not s.endswith('\n\n') and not any(x in s for x in ['comment_placeholder','param_placeholder','class_word_placeholder'])
 b=chr(92)
 t=s[:-1].replace(b,b*4).replace('"',b*2+'x22').replace('#',b*2+'x23').replace('\r',b*2+'r').replace('\n',b*2+'n')
 return 'someone says "'+t+'"\n'
wrap={'precious':precious}
labels={'precious':['Precious','jessicabettsftw/my_precious']}
def register(reg):
 reg('precious','ruby',['--disable-gems','/tools/rubypc/main.rb'],[('someone says 6 gives aid to 7\n','42\n'),('Value is 3\nsomeone says Value\n','3\n'),(precious('a"b\\c🐍#{3}\nd\n'),'a"b\\c🐍#{3}\nd\n')],'github.com/jessicabettsftw/my_precious')
