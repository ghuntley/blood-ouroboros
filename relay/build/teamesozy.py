def geubsik(s):
 assert s.endswith('\n')
 text=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27')
 return "앙 '"+text+"'띠~\n" 
wrap={'geubsik':geubsik}
labels={'geubsik':['Geubsik','GeubsikLang/GeubsikPy']}
def register(reg):
 reg('geubsik','python',['-B','/tools/teamesozy/main.py'],[('앙 6 * 7띠~','42\n'),('헬로월드는 39인거 ㅇㅈ? ㅇㅇㅈ~\n앙 헬로월드 + 3띠~','42\n'),(geubsik('a"b\n'),'a"b\n')],'github.com/GeubsikLang/GeubsikPy/tree/2cf4d59234b733e78a61c3af638264f973bc30fe')
