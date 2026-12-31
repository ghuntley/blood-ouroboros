def tailor(s):
 assert s.endswith('\n')
 text=s.encode('unicode_escape').decode('ascii')
 for c in ['"', "'", '#']:
  text=text.replace(c,'\\x%02x'%ord(c))
 return "embroider garment '"+text+"'\nhem garment\nsell\n" 
wrap={'tailor':tailor}
labels={'tailor':['Tailor','wompking/tailorlang']}
def register(reg):
 reg('tailor','python',['-B','/tools/teamesozh/main.py','-'],[("embroider garment 'Hello'\nsell\n",'Hello'),("embroider garment 'fo'\nembroider garment -a 'o'\nsell\n",'foo'),(tailor('a"c\n'),'a"c\n')],'github.com/wompking/tailorlang/tree/c783293e42d53366022b98064fc3f9f7c3962e75')
