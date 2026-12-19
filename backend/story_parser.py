"""Small, conservative offline parser for tested Hindi/English/Dutch/Spanish phrases.

It also infers citizenship from where a person lives and says so (see parse_story_detailed). This is the Python twin of
parseStoryDetailed in frontend/js/engine.js: keep the two in step.

This is a fallback aid, not a general language model. Every returned fact must be shown for user confirmation.
"""
import re


_L = r"(?:[^\W\d_]|[\u0900-\u097F\u0B80-\u0BFF])"
_B = r"(?<![\wऀ-ॿ஀-௿])"
_A = r"(?![\wऀ-ॿ஀-௿])"


def _wb(words):
    return re.compile(_B + "(?:" + words + ")" + _A, re.I)


def _title(x):
    return re.sub(r"(^|[\s-])(\w)", lambda m: m.group(1) + m.group(2).upper(), str(x).strip())


def _nat(x):
    return x.upper() if x in ("us", "uk", "usa", "uae") else _title(x)


STATE_PLACES = {
    "Maharashtra": ["maharashtra", "महाराष्ट्र", "mumbai", "pune", "nagpur", "nashik", "thane", "kalyan", "kolhapur", "solapur"],
    "Karnataka": ["karnataka", "कर्नाटक", "bengaluru", "bangalore", "mysuru", "mysore", "mangaluru", "hubballi"],
    "Tamil Nadu": ["tamil nadu", "தமிழ்நாடு", "तमिलनाडु", "chennai", "coimbatore", "madurai", "tiruchirappalli"],
    "Delhi": ["delhi", "दिल्ली", "new delhi"],
    "Andhra Pradesh": ["andhra pradesh", "visakhapatnam", "vijayawada", "tirupati", "amaravati"],
    "Arunachal Pradesh": ["arunachal pradesh", "itanagar"],
    "Assam": ["assam", "guwahati"],
    "Bihar": ["bihar", "patna", "gaya"],
    "Chhattisgarh": ["chhattisgarh", "raipur"],
    "Goa": ["goa", "panaji"],
    "Gujarat": ["gujarat", "ahmedabad", "surat", "vadodara", "rajkot", "gandhinagar"],
    "Haryana": ["haryana", "gurugram", "gurgaon", "faridabad"],
    "Himachal Pradesh": ["himachal pradesh", "shimla"],
    "Jharkhand": ["jharkhand", "ranchi", "jamshedpur"],
    "Kerala": ["kerala", "thiruvananthapuram", "trivandrum", "kochi", "kozhikode"],
    "Madhya Pradesh": ["madhya pradesh", "bhopal", "indore", "gwalior", "jabalpur"],
    "Manipur": ["manipur", "imphal"],
    "Meghalaya": ["meghalaya", "shillong"],
    "Mizoram": ["mizoram", "aizawl"],
    "Nagaland": ["nagaland", "kohima"],
    "Odisha": ["odisha", "orissa", "bhubaneswar", "cuttack"],
    "Punjab": ["punjab", "ludhiana", "amritsar"],
    "Rajasthan": ["rajasthan", "jaipur", "jodhpur", "udaipur"],
    "Sikkim": ["sikkim", "gangtok"],
    "Telangana": ["telangana", "hyderabad", "warangal"],
    "Tripura": ["tripura", "agartala"],
    "Uttar Pradesh": ["uttar pradesh", "lucknow", "kanpur", "varanasi", "agra", "noida", "ghaziabad", "prayagraj", "meerut"],
    "Uttarakhand": ["uttarakhand", "dehradun", "haridwar", "nainital", "haldwani"],
    "West Bengal": ["west bengal", "kolkata", "howrah", "siliguri"],
    "Jammu and Kashmir": ["jammu and kashmir", "jammu & kashmir", "kashmir", "srinagar", "jammu"],
    "Ladakh": ["ladakh", "leh"],
    "Puducherry": ["puducherry", "pondicherry"],
    "Chandigarh": ["chandigarh"],
}
_NAT = ("nepali|nepalese|bangladeshi|pakistani|sri lankan|srilankan|bhutanese|afghan|burmese|chinese|american|british|canadian|"
        "australian|german|french|italian|spanish|dutch|japanese|korean|russian|iranian|iraqi|saudi|emirati|nigerian|kenyan|"
        "south african|ethiopian|egyptian|brazilian|mexican|maldivian|thai|vietnamese|indonesian|malaysian|singaporean|filipino|"
        "turkish|irish|swiss|swedish|norwegian|danish|finnish|polish|ukrainian|israeli|new zealander|belgian|portuguese|greek|tibetan")
_CTRY = ("nepal|bangladesh|pakistan|sri lanka|bhutan|afghanistan|myanmar|burma|china|the usa|usa|the us|the united states|united states|"
         "america|the uk|uk|united kingdom|britain|canada|australia|germany|france|italy|spain|netherlands|holland|japan|south korea|"
         "russia|iran|iraq|saudi arabia|the uae|uae|nigeria|kenya|south africa|ethiopia|egypt|brazil|mexico|maldives|thailand|vietnam|"
         "indonesia|malaysia|singapore|the philippines|philippines|turkey|ireland|switzerland|sweden|norway|denmark|finland|poland|"
         "ukraine|israel|new zealand|belgium|portugal|greece|tibet")
_REL = re.compile(
    r"(?:\b(?:my|our)\s+(?:(?:elder|younger|late|older|eldest|youngest)\s+)?(?:father|mother|dad|mom|mum|parents?|son|daughter|brother|"
    r"sister|husband|wife|spouse|uncle|aunt|grandfather|grandmother|grandparents?|friend|neighbou?r|in-laws?|children|kids?|boss)\b|"
    r"\bmi\s+(?:padre|madre|hijo|hija|esposo|esposa|hermano|hermana)\b|\bmijn\s+(?:vader|moeder|zoon|dochter|man|vrouw|broer|zus)\b|"
    r"मेरे\s+(?:पिता|पिताजी|पापा|बेटे|बेटा|बेटी|भाई|बहन|पति|पत्नी)|मेरी\s+(?:माँ|बेटी|बहन|पत्नी)|मेरा\s+(?:बेटा|भाई|पति))")
_SELF = re.compile(r"\b(?:i am|i'm|i work|i run|i own|i study|i cultivate|i have been)\b|मैं|\bsoy\b|\bestoy\b|\bik ben\b|\bik\b|\byo\b")
_OCC = [
    ("Farmer", r"farmers?|cultivators?|agricultur(?:ist|alist)s?|kisaan|kisan(?!\s+(?:credit|samman|maan))|agricultor(?:es|a)?|boer|boerin|किसान|i cultivate"),
    ("Student", r"students?|estudiante|studying|pursuing\s+(?:a|my|an)?\s*(?:degree|b\.?tech|m\.?tech|b\.?sc|b\.?com|b\.?a|mba|diploma|graduation|post-?graduation|phd|studies|course)|i study|ik studeer|विद्यार्थी|छात्र|छात्रा"),
    ("Entrepreneur", r"entrepreneurs?|co-?founders?|founders?|start-?ups?|business\s*(?:owner|woman|man)|(?:run|running|own|owns)\s+(?:a|my|an|our)\s+(?:own\s+)?(?:[a-z]+\s+){0,2}(?:business|company|shop|enterprise)|emprendedor(?:a)?|ondernemer|उद्यमी|व्यवसायी"),
    ("Retired", r"retired|pensioners?|retirees?|jubilad[oa]|retirado|gepensioneerd|सेवानिवृत्त|पेंशनभोगी"),
    ("Salaried", r"salaried|empleado|loondienst|वेतनभोगी|(?:i am|i'm)\s+employed|i work (?:in|at|for) (?:a|an)\s+(?:company|firm|bank|office)"),
    ("Unemployed", r"unemployed|jobless|out of work|desempleado|werkloos|बेरोज़गार|बेरोजगार"),
]


def _about_relative(s, idx, length):
    b = s[:idx]
    k = max(b.rfind(ch) for ch in ".;!?\n,।")
    c = b[k + 1:]
    cuts = list(re.finditer(r"\b(?:although|though|but|while|whereas|however|yet)\b", c))
    if cuts:
        c = c[cuts[-1].end():]
    if re.match(r"\s*(?:family|household|relatives)\b", s[idx + length:]):
        return True
    rel = list(_REL.finditer(c))
    if not rel:
        return False
    me = list(_SELF.finditer(c))
    return not (me and me[-1].start() > rel[-1].start())


_NOT = re.compile(r"\b(?:not|never|no longer)\s+(?:(?:a|an|currently|really|been)\s+){0,3}$")


def _other_person(s, idx, length):
    clause = re.split(r"[.;!?\n,।]", s[:idx])[-1]
    if re.search(r"\b(?:mere|meri|mera)\s+(?:papa|pitaji|mummy|maa|beta|beti|bhai|behen|pati|patni|dad|mom)\b", clause):
        return True
    return _about_relative(s, idx, length)


def _amount(x):
    v = re.sub(r"[₹$€\s]", "", str(x))
    if re.fullmatch(r"\d{1,3}(?:,\d{2,3})+", v): v = v.replace(",", "")
    elif "," in v and "." not in v: v = v.replace(",", ".")
    else: v = v.replace(",", "")
    return float(v.rstrip("."))


def parse_story_detailed(text):
    """Facts plus where inferred ones came from: {"facts", "inferred": {fact: {label, kind}}, "name", "notes"}."""
    t = re.sub(r"\brs\.(?=\s*\d)", "rs", str(text or ""), flags=re.I)
    s = t.lower()
    o = t if len(t) == len(s) else s
    facts, inferred, notes = {}, {}, {}
    place = lambda h: _title(o[h[1]:h[1] + h[2]])

    age_rx = (r"\b(?:i am|i'm|aged)\s+(?:an?\s+)?(\d{1,3})\b(?!\s*(?:%|lakh|acre|hectare))",
              r"\b(\d{1,3})[\s-]*(?:years?|yrs?)[\s-]*old\b",
              r"\b(?:tengo|edad(?: de)?|ik ben|leeftijd(?: is)?)\s*(\d{1,3})\s*(?:años|jaar)?",
              r"(?:^|\s)(\d{1,3})\s*(?:वर्ष|साल|saal\b)",
              r"(?:मेरी\s+(?:आयु|उम्र)\s+है|आयु)\s*(\d{1,3})")
    for pattern in age_rx:
        for m in re.finditer(pattern, s):
            if not _other_person(s, m.start(), len(m.group(0))):
                facts["age"] = int(m.group(1)); break
        if "age" in facts: break

    hits = []
    for st, names in STATE_PLACES.items():
        for n in names:
            for x in _wb(re.escape(n)).finditer(s):
                hits.append((st, x.start(), len(x.group(0))))
    hits.sort(key=lambda h: h[1])
    states = list(dict.fromkeys(h[0] for h in hits))
    if len(states) == 1:
        facts["state"] = states[0]
    elif len(states) > 1:
        res = list(dict.fromkeys(h[0] for h in hits if re.search(
            r"(?:live|living|lives|reside|residing|resident|based|staying|settled|located)\b[^.;,!?\n]*$", s[max(0, h[1] - 40):h[1]])))
        if len(res) == 1:
            facts["state"] = res[0]

    neg = re.search(r"not an indian citizen|not a citizen of india|not indian\b|non[- ]indian|i am not an indian|no soy ciudadan[oa] india|geen indiaas staatsburger|भारतीय नागरिक नहीं", s)
    pos = re.search(r"indian citizen|indian national|citizen of india|(?:i am|i'm)\s+(?:an?\s+)?indian\b|ciudadan[oa] (?:indio|india)|ciudadanía india|indiaas staatsburger|indiase burger|भारतीय नागरिक", s)
    other = None
    other_rx = [
        (re.compile(rf"(?:\bi am|\bi'm|\bi hold|\bi have)\s+(?:an?\s+|the\s+)?({_NAT}|us|uk|usa|uae)\s+(?:citizen|national|passport)"), lambda x: f"{_nat(x.group(1))} citizen stated"),
        (re.compile(rf"(?:\bi am|\bi'm)\s+(?:an?\s+)?({_NAT})\b(?!\s*-?\s*(?:indian|origin))"), lambda x: f"{_nat(x.group(1))} stated"),
        (re.compile(rf"{_B}({_NAT})\s+(?:citizen|national)\b"), lambda x: f"{_nat(x.group(1))} citizen stated"),
        (re.compile(rf"(?:citizen(?:ship)?|national|passport)\s+(?:of|from)\s+({_CTRY})\b"), lambda x: f"citizen of {_title(x.group(1))} stated"),
    ]
    for rx, lab in other_rx:
        for x in rx.finditer(s):
            if not _about_relative(s, x.start(), len(x.group(0))):
                other = lab(x); break
        if other: break
    ambiguous = re.search(r"\b(?:oci|nri|pio|overseas citizen of india|person of indian origin|international student|foreign student|foreign national)\b", s)
    if neg: facts["indian_citizen"] = False
    elif pos: facts["indian_citizen"] = True
    elif other:
        facts["indian_citizen"] = False; inferred["indian_citizen"] = {"label": other, "kind": "stated"}
    elif not ambiguous and hits:
        h = next((h for h in hits if h[0] == facts.get("state")), hits[0])
        facts["indian_citizen"] = True; inferred["indian_citizen"] = {"label": place(h), "kind": "inferred"}
    elif not ambiguous and "₹" in s:
        facts["indian_citizen"] = True; inferred["indian_citizen"] = {"label": "₹ amounts", "kind": "inferred"}

    best = None
    for value, words in _OCC:
        for x in _wb(words).finditer(s):
            if _other_person(s, x.start(), len(x.group(0))) or _NOT.search(s[:x.start()]): continue
            if best is None or x.start() < best[1]: best = (value, x.start())
            break
    if best: facts["occupation"] = best[0]

    money_prefix = r"(annual family income|family income|household income|annual income|income|ingreso familiar|ingresos?|gezinsinkomen|inkomen|वार्षिक पारिवारिक आय|परिवार की आय|वार्षिक आय|आय)"
    money = re.compile(money_prefix + r"\s*(?:(?:is|of|:|=|है|में)\s*)?(?:₹|rs\.?|rupees?|रुपये|रुपया|€)?\s*([\d][\d,.]*)\s*(lakh|lakhs|lac|lacs|लाख)?")
    fam = unspec = personal = None
    for x in money.finditer(s):
        try: n = _amount(x.group(2))
        except ValueError: continue
        v = round(n * (100000 if x.group(3) else 1))
        pre = s[max(0, x.start() - 20):x.start()] + x.group(1)
        post = s[x.end():x.end() + 20]
        if re.search(r"family|household|familiar|gezins|परिवार|combined", pre):
            if fam is None: fam = v
        elif re.search(r"\b(?:my own|my personal|personal|own|individual|my salary|i earn|i make|monthly)\b", pre) or re.search(r"per month|a month|monthly|/month|महीने|al mes|per maand", post):
            if personal is None: personal = v
        elif unspec is None: unspec = v
    income = fam if fam is not None else unspec
    if income is not None: facts["income"] = income
    elif personal is not None:
        notes["income"] = f"You gave a personal or monthly income (₹{personal:,}). Schemes use annual family income, so please enter that."

    gbest = None
    for val, words in (("Female", "woman|female|girl|lady|mujer|vrouw|महिला|लड़की|औरत"), ("Male", "man|male|boy|gentleman|hombre|mannelijk|पुरुष|लड़का")):
        rx = re.compile(r"(?:\bi am|\bi'm|मैं|\bsoy|\bik ben|my gender is)([^.;!?\n।]{0,50}?)" + _B + "(" + words + ")" + _A)
        for x in rx.finditer(s):
            if not _REL.search(x.group(1)):
                if gbest is None or x.start() < gbest[1]: gbest = (val, x.start())
                break
    if gbest: facts["gender"] = gbest[0]

    m = re.search(r"(?:my name is|my name's|i am called|i'm called|me llamo|mi nombre es|mijn naam is|ik heet|मेरा नाम)\s+((?:" + _L + r"\.|" + _L + r"(?:" + _L + r"|['’-])*)(?:\s+(?:" + _L + r"\.|" + _L + r"(?:" + _L + r"|['’-])*)){0,3})", o, re.I)
    if m:
        stop = {"and", "i", "i'm", "y", "en", "और", "मैं", "from", "is", "am", "a", "an", "the", "है", "hai", "but", "im"}
        w = m.group(1).split()
        while w and w[-1].lower() in stop: w.pop()
        if w: w[-1] = w[-1].rstrip(".,;:'’")
        if w and w[-1]: notes["name"] = " ".join(x if x != x.lower() else _title(x) for x in w)

    bank_neg = r"no\s+(?:a\s+)?bank account|don't have\s+(?:a\s+)?bank account|do not have\s+(?:a\s+)?bank account|no tengo\s+(?:una\s+)?cuenta bancaria|geen\s+(?:een\s+)?bankrekening|heb geen\s+bankrekening|बैंक खाता नहीं"
    bank_pos = r"bank account|cuenta bancaria|spaarrekening|bankrekening|बैंक खाता"
    if re.search(bank_neg, s): facts["bank"] = False
    elif re.search(bank_pos, s): facts["bank"] = True

    tax_neg = r"(?:do not|don't|not an|no soy|geen|betaal geen)\s+(?:(?:pay|pagar|betaal)\s+)?(?:an?\s+)?(?:income[- ]?tax|taxpayer)|no pago (?:el )?impuesto sobre la renta|आयकर नहीं|आयकरदाता नहीं"
    tax_pos = r"pay income tax|income[- ]?tax payer|pago impuesto sobre la renta|inkomstenbelastingbetaler|inkomstenbelasting betaal|आयकर देता|आयकरदाता हूँ"
    if re.search(tax_neg, s): facts["income_tax"] = False
    elif re.search(tax_pos, s): facts["income_tax"] = True
    for rx in (r"\b(sc|st|obc|ews)[\s-]*(?:category|caste|community)\b", r"\b(?:category|caste)\s*(?:is|:)?\s*(sc|st|obc|ews)\b",
               r"\bscheduled (caste|tribe)\b"):
        m = next((x for x in re.finditer(rx, s) if not _other_person(s, x.start(), len(x.group(0))) and not _NOT.search(s[:x.start()])), None)
        if m:
            facts["social_category"] = {"caste": "SC", "tribe": "ST"}.get(m.group(1), m.group(1).upper()); break
    if re.search(r"\bbpl\b|below[- ]poverty[- ]line", s):
        facts["bpl"] = not re.search(r"(?:\bno|\bnot|don't have|do not have|without)\s+(?:(?:a|an|on|the|in)\s+){0,2}(?:bpl|below)", s)
    for m in re.finditer(r"\b(?:doing|pursuing|studying|in)\s+(?:my\s+)?(?:(?:first|second|third|final|1st|2nd|3rd)[- ]year\s+(?:of\s+)?)?(?:b\.?\s?tech|engineering|polytechnic)\b|\b(?:b\.?\s?tech|engineering)\s+(?:first|second|third|final|1st|2nd|3rd)[- ]year\b", s):
        if not _other_person(s, m.start(), len(m.group(0))) and not _NOT.search(s[:m.start()]):
            facts["occupation"] = "Student"; facts["study_level"] = "AICTE technical degree or diploma"; break
    if "income" not in facts:
        m = re.search(r"\b(?:dad|father|mom|mother|husband|wife|papa)\s+(?:earns|makes)\s+(?:₹|rs\.?\s*)?([\d][\d,.]*)\s*(lakhs?|lac)?", s)
        if m:
            v = round(_amount(m.group(1)) * (100000 if m.group(2) else 1))
            notes["income"] = f"You mentioned one family member earning ₹{v:,}. Schemes use yearly family income, so please enter the total."
    m = re.search(r"\bi (?:own|have) (?:\w+ )?(?:farm ?land|agricultural land)\b|\bi own (?:a )?farm\b", s)
    if m:
        facts["land_relation"] = "Owner"
    return {"facts": facts, "inferred": inferred, "name": notes.get("name", ""), "notes": notes}


def parse_story(text):
    return parse_story_detailed(text)["facts"]


def enrich(text, facts):
    """Apply the citizenship rule to facts that came from any extractor (including the LLM).

    What the person states wins; living in India is only a labelled inference; a missing fact is never guessed.
    Returns (facts, inferred) where inferred says where a citizenship value came from.
    """
    d = parse_story_detailed(text)
    out, inferred = dict(facts or {}), {}
    if "indian_citizen" in d["inferred"]:
        info = d["inferred"]["indian_citizen"]
        if info["kind"] == "stated" or "indian_citizen" not in out:
            out["indian_citizen"] = d["facts"]["indian_citizen"]
        if out.get("indian_citizen") == d["facts"]["indian_citizen"]:
            inferred["indian_citizen"] = info
    elif "indian_citizen" in d["facts"] and d["facts"]["indian_citizen"] is False:
        out["indian_citizen"] = False
    return out, inferred
