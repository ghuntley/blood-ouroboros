def shyaru(s):
 assert s.endswith('\n') and len(s.splitlines())==1
 pieces=s[:-1].split('"')
 assert not any(p.endswith('\\') for p in pieces)
 return ''' + '"' + '''.join('"'+p+'"' for p in pieces)+';\n'
wrap={'shyaru':shyaru}
labels={'shyaru':['Shyaru','SeavantUUz/Shyaru']}
def register(reg):
 reg('shyaru','python',['-B','/tools/goteampyqtz/shyarurun.py'],[('6 * 7;\n','42\n'),("a = 15; a + 2;\n",'17\n'),(shyaru("a'b\"c\\d\n"),"a'b\"c\\d\n")],'github.com/SeavantUUz/Shyaru')
