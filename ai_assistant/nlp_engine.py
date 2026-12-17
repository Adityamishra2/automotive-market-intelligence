import re
from rapidfuzz.distance import DamerauLevenshtein

ALIASES={'ELECTRIC VEHICLES':'EV','ELECTRIC VEHICLE':'EV','ELECTRIC':'EV','EVS':'EV','PURE ETHANOL':'ETHANOL(E100)','E100':'ETHANOL(E100)','FLEX FUEL':'FLEX-FUEL(ETHANOL)','FLEX-FUEL':'FLEX-FUEL(ETHANOL)','GASOLINE':'PETROL','COMPRESSED NATURAL GAS':'CNG'}
TERMS='REGISTRATION REGISTRATIONS MANUFACTURER MANUFACTURERS LAUNCHED INTRODUCED MONTHLY QUARTERLY YEARLY COMPARE GROWTH MARKET SHARE HIGHEST LOWEST AVERAGE ETHANOL'.split()
COMMON=set('HOW MANY WHAT WHICH WHEN WHERE WAS WERE IS ARE HAVE HAS HAD WILL WOULD COULD SHOULD CAN YOU ME THE THIS THAT THESE THOSE ABOUT SHOW GIVE TELL PLEASE TOTAL COUNT VOLUME VEHICLE VEHICLES REGISTERED REGISTER SALES YEAR YEARS MONTH MONTHS TOP BOTTOM FIRST LAST RECORDED DATE HISTORY TREND TRENDS MORE LESS THAN BETWEEN FROM WITH WITHOUT AND FOR NOT ALL SAME OTHER OTHERS FUEL FUELS TYPE TYPES NAME NAMES LIST DATA COVERAGE COMPANY COMPANIES BRAND BRANDS OEM OEMS MAKE MAKES GAINED LOST FASTEST DECLINING ANNUAL YOY MOM IN OF BY TO VS AT ON AS OR NO MAY MARCH APRIL JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER JANUARY FEBRUARY'.split())
LAUNCH='This is the first recorded registration within the available VAHAN dataset, not the official launch date.'
SALES='VAHAN records registrations, which may differ from actual retail sales.'
def normalize_question(question, makers=None, fuels=None):
    q=' '.join(question.upper().strip().rstrip('?!.,').split()); corrections={}; notes=[]; clarification=None
    if re.search(r'\bSALES\b',q): notes.append(SALES)
    entities={str(x).upper() for x in list(makers or [])+list(fuels or [])}
    aliases={k:v for k,v in ALIASES.items() if v in entities}
    protected={}
    def protect(value):
        token=f'__ENTITY{len(protected)}__'; protected[token]=value; return token
    for name in sorted(entities|set(aliases),key=len,reverse=True):
        q=re.sub(r'(?<!\w)'+re.escape(name)+r'(?!\w)',lambda m:protect(aliases.get(name,name)),q)
    candidates=sorted(set(TERMS)|{x for x in entities if x.isalpha() and len(x)>=4})
    def correct(m):
        nonlocal clarification
        w=m.group()
        if w in COMMON or w in candidates or len(w)<4: return w
        ranked=sorted((DamerauLevenshtein.distance(w,c),c) for c in candidates)
        if not ranked: return w
        d,c=ranked[0]; limit=1 if len(w)<8 else 2
        if d>limit or d/max(len(w),len(c))>0.26: return w
        tied=[x for dist,x in ranked if dist==d]
        if len(tied)>1:
            clarification=f'Which did you mean by {w}: '+', '.join(tied)+'? Please repeat your question with the correct name.'; return w
        corrections[w]=c
        return protect(c) if c in entities else c
    q=re.sub(r'\b[A-Z]+\b',correct,q)
    for token,value in protected.items(): q=q.replace(token,value)
    remaining=q.replace('FLEX-FUEL(ETHANOL)','').replace('ETHANOL(E100)','')
    if re.search(r'\bETHANOL\b',remaining): clarification='Do you mean ETHANOL(E100) or FLEX-FUEL(ETHANOL)? Please repeat your question with the fuel type.'
    q=re.sub(r'^(?:(?:PLEASE|CAN YOU|COULD YOU|TELL ME|SHOW ME|GIVE ME)\s+)+','',q)
    q=re.sub(r'\bWAS\s+(.+?)\s+WAS\s+LAUNCHED\b',r'WAS \1 LAUNCHED',q)
    if re.search(r'\b(?:LAUNCHED|INTRODUCED|LAUNCH DATE)\b',q):
        notes.append(LAUNCH)
        q=re.sub(r'^WHEN WAS (.+?) (?:LAUNCHED|INTRODUCED)$',r'FIRST RECORDED REGISTRATION OF \1',q)
    q=re.sub(r'\bSALES(?: VOLUME)?\b','REGISTRATIONS',q)
    q=re.sub(r'^HOW MANY (.+?)(?: VEHICLES)? (?:WERE |ARE )?REGISTERED IN (20\d{2})$',r'TOTAL REGISTRATIONS OF \1 IN \2',q)
    q=re.sub(r'^(.+?) VOLUME (20\d{2})$',r'TOTAL REGISTRATIONS OF \1 IN \2',q)
    q=re.sub(r'^(20\d{2}) (.+?) COUNT$',r'TOTAL REGISTRATIONS OF \2 IN \1',q)
    if re.fullmatch(r'HOW MANY FUEL(?: TYPE)?S? (?:ARE THERE|DO WE HAVE|ARE AVAILABLE)',q): q='HOW MANY FUEL TYPES ARE THERE'
    if q in {'FUEL NAME','FUEL NAMES','NAME OF FUELS','WHAT ARE THE FUELS'}: q='LIST FUEL TYPES'
    if re.search(r'\b2026\b',q): notes.append('2026 data covers January to November only.')
    return dict(original_question=question,normalized_question=q,corrections=corrections,disclaimers=notes,clarification=clarification)

if __name__=='__main__':
    from query_engine import master_data
    while True:
        q=input('Ask your question (or type exit): ')
        if q.strip().lower()=='exit': break
        print(normalize_question(q,*master_data()))
