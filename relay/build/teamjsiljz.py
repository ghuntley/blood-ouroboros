def jizzlang(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s and chr(92) not in s
 return 'buss("'+s[:-1]+'");\n'
wrap={'jizzlang':jizzlang}
labels={'jizzlang':['JIZZ','jizz-lang 1.4.5 / QuickJS']}
def register(reg):
 reg('jizzlang','qjs',['--std','--script','/tools/teamjsiljz-jizzlang.js'],[('ts n = 6; buss(n * 7);','42\n'),('buss([1,2,3][1]);','2\n')],'github.com/JZOnTheGit/.jizz/tree/556424f8f0d1e01f2a8977d2f858039a210c8fa1')
def jp_bridge(s):
 assert s.endswith('\n') and '\\' not in s
 assert 'zzJp1zz' not in s and 'zzJp2zz' not in s
 t=s[:-1].replace('"','zzJp1zz').replace("'","zzJp2zz")
 return "見せる(置換(置換('"+t+"','zzJp1zz',文字変換(34)),'zzJp2zz',文字変換(39)));\n"
