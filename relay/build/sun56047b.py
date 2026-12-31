import ivy50629a as ivy
def pal(s):
 assert not set("*'") & set(s)
 return ivy.frame(s,"Print '","'")
wrap={'palsun47':pal}
labels={'palsun47':['PAL','Pedagogic Algorithmic Language let expressions, application and Print / CPython WASI']}
negative='let y = 3 in Print z'
def register(reg):
 reg('palsun47','python',['-B','/tools/sun56047b/pal.py'],[('Print (6*7)','42'),('let x = 9 in Print (x*x-1)','80'),("Print 'a*n'; Print 19",'a\n19'),('let x = 2 in Print (x + 4*3)','14')],'softwarepreservation.computerhistory.org/PAL/Pal-ref-man.pdf')
