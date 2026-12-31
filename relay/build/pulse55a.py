def pkg(body,meta=''):
 return 'EAPI=8\nDESCRIPTION="Text example"\nSLOT="0"\nLICENSE="MIT"\n'+meta+'pkg_info() {\n'+body+'\n}\n'
def ebuild(s):
 return pkg("printf '%s' '"+s.replace("'","'\\''")+"'")
wrap={'gentooebuild':ebuild}
labels={'gentooebuild':['Gentoo Ebuild','EAPI 8 metadata and pkg_info interpreter / WASI Python']}
def register(reg):
 reg('gentooebuild','python',['-B','/tools/pulse55a/run.py'],[
 (pkg('if use docs; then\necho yes\nelse\necho no\nfi','IUSE="+docs"\n'),'yes\n'),
 (pkg('use opt || echo "$SLOT:$EAPI"','IUSE="opt"\n'),'0:8\n'),
 (pkg('echo "$DESCRIPTION"'),'Text example\n'),
 (ebuild("a'b\n$test \\x"),"a'b\n$test \\x")],'devmanual.gentoo.org/ebuild-writing/functions/pkg_info/')
