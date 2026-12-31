def formcalc(s):
 return '"'+s.replace(chr(92),chr(92)+'u005c').replace('"','""')+'"\n'
wrap={'formcalc':formcalc}
labels={'formcalc':['FormCalc','formcalc-interpreter']}
def register(reg):
 reg('formcalc','teamrustcq',[],[('6 * 7','42'),('Concat("a", "b")','ab'),('"A""B"','A"B')],'github.com/pdfluent/pdfluent-sdk')
