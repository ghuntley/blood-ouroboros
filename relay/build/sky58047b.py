def gal(s):
 assert '"' not in s and '\\' not in s and '\n' not in s
 return '"'+s[:1]+'"&"'+s[1:]+'"' 
wrap={'galsky47':gal}
labels={'galsky47':['Galileo','Record expressions and typed projection, Galileo 97 syntax / CPython WASI']}
negative='[Name:="Robin";Age:=9].Year'
def register(reg):
 reg('galsky47','python',['-B','/tools/sky58047b/gal.py'],[('[N:=6*7;M:=0].N','42'),('[Name:="A" & "da"].Name','Ada'),('[A:=[B:=9-2];C:=6].A.B+1','8'),('[X:=3+5;Y:=4].X*[Y:=5].Y','40')],'www.odbms.org/wp-content/uploads/2013/11/040.01-Albano-View-Operations-on-Objects-with-Roles-for-a-Statically-Typed-Database-Language-1999.pdf')
