def query(e,where=''):
 return 'define view entity ZRelay as select from zdemo_abap_fli { '+e+' as Result }'+where+'\n'
def enc(s):
 assert s.isascii() and s.count('\n')==1 and s.endswith('\n') and s[-2]!=' '
 return query("concat('"+s[0]+"','"+s[1:-1].replace("'","''")+"')"," where carrid = 'LH'")
wrap={'cds19':enc}
labels={'cds19':['ABAP CDS','CDS view entities, single-column projection and selection / CPython WASI']}
reject={'cds19':query('bogus')}
def dyn(d,k):return d
def register(reg):
 reg('cds19','python',['-B','/tools/sky58019a/main.py'],[
 (query("concat(lower(carrid),planetype)"),"lhA320\naaB737\n"),
 (query("seatsmax + 5 * 2"," where carrid = 'AA'"),"190\n"),
 (query("upper('isn''t')"," where seatsmax = 150"),"ISN'T\n")],
 'help.sap.com/viewer/cc0c305d2feb47fb812fd1a3a6c7c852/latest/en-US/4e9d12a16e391014adc9fffe4e204223.html')
