"""Reviewed prompt and result strings for supported API locales."""

HI = {
 "age":("आयु","आपकी आयु कितनी है?"),
 "indian_citizen":("भारतीय नागरिकता","क्या आप भारतीय नागरिक हैं?"),
 "state":("राज्य","आप किस राज्य में रहते हैं?"),
 "occupation":("व्यवसाय","आप क्या काम करते हैं?"),
 "income":("वार्षिक पारिवारिक आय (₹)","आपकी वार्षिक पारिवारिक आय कितनी है?"),
 "bank":("अपने नाम का बचत बैंक खाता","क्या आपके अपने नाम पर बचत बैंक खाता है?"),
 "income_tax":("आयकरदाता","क्या आपने पिछले आकलन वर्ष में आयकर दिया है?"),
 "land_record":("भूमि अभिलेख में खेती योग्य भूमि","क्या खेती योग्य भूमि राज्य के भूमि अभिलेख में दर्ज है?"),
 "land_2019":("1 फ़रवरी 2019 तक भूमि या विरासत","क्या परिवार के पास 1 फ़रवरी 2019 तक भूमि थी या बाद में विरासत में मिली?"),
 "govt_service":("अपवर्जित सरकारी सेवा या पेंशन","क्या किसान परिवार में कोई अपवर्जित सरकारी सेवा में है या पेंशन प्राप्त करता है?"),
 "public_office":("सूचीबद्ध सार्वजनिक पद","क्या किसान परिवार में किसी ने सूचीबद्ध सार्वजनिक पद संभाला है?"),
 "professional":("पंजीकृत पेशेवर","क्या परिवार में कोई पंजीकृत पेशेवर के रूप में काम करता है?"),
 "top20":("कक्षा 12 में शीर्ष 20 प्रतिशत","क्या आप कक्षा 12 में अपने बोर्ड और विषय समूह के शीर्ष 20 प्रतिशत में थे?"),
 "regular_course":("मान्यता प्राप्त संस्थान में नियमित डिग्री","क्या आप मान्यता प्राप्त संस्थान में नियमित डिग्री पाठ्यक्रम में हैं?"),
 "other_scholarship":("अन्य छात्रवृत्ति या शुल्क छूट","क्या आपको कोई अन्य छात्रवृत्ति या शुल्क छूट मिल रही है?"),
 "new_enterprise":("नया उद्यम शुरू करना","क्या यह मौजूदा इकाई का विस्तार नहीं बल्कि नया उद्यम है?"),
 "project_cost":("प्रस्तावित परियोजना लागत (₹)","प्रस्तावित परियोजना की लागत कितनी है?"),
 "manufacturing":("विनिर्माण परियोजना","क्या प्रस्तावित उद्यम विनिर्माण परियोजना है?"),
 "education8":("कक्षा 8 उत्तीर्ण","क्या आपने कम से कम कक्षा 8 उत्तीर्ण की है?"),
 "girl_child_cutoff":("1 अप्रैल 2023 या उसके बाद जन्मी बालिका","क्या बालिका का जन्म 1 अप्रैल 2023 या उसके बाद हुआ था?"),
 "ration_card":("परिवार का राशन कार्ड वर्ग","क्या परिवार का राशन कार्ड पीला, नारंगी या अन्य श्रेणी का है?"),
 "family_planning":("जहाँ लागू हो परिवार नियोजन शर्त","जहाँ योजना के चरण में आवश्यक हो, क्या परिवार नियोजन प्रमाणपत्र दिया जा सकता है?"),
 "family_planning_required":("परिवार नियोजन प्रमाणपत्र आवश्यक है","क्या यह योजना का वह चरण है जिसमें परिवार नियोजन प्रमाणपत्र देना आवश्यक है?"),
 "family_composition_eligible":("परिवार की संरचना पात्रता शर्त पूरी करती है","क्या बालिका के परिवार की संरचना योजना की एक/दो बालिकाओं वाली शर्त पूरी करती है?"),
}


def catalog_questions(facts, language="en"):
    if language == "en":
        return {key: {"label": spec["label"], "question": spec["q"]} for key, spec in facts.items()}
    table = HI if language == "hi" else NL if language == "nl" else ES if language == "es" else {}
    return {key: {"label": table.get(key, (spec["label"], spec["q"]))[0],
                  "question": table.get(key, (spec["label"], spec["q"]))[1]} for key, spec in facts.items()}


def outcome_sentence(name, outcome, language="en"):
    if language == "en":
        word = {"eligible":"eligible", "not":"not eligible", "unknown":"undecided: more information is needed"}.get(outcome, "not applicable")
        return f"Based on what you told us, the result for {name} is {word}."
    words = {
        "hi": {"eligible":"पात्र", "not":"पात्र नहीं", "unknown":"अभी निर्णय के लिए और जानकारी चाहिए", "not_applicable":"इस स्थान पर लागू नहीं"},
        "nl": {"eligible":"mogelijk in aanmerking komend", "not":"niet in aanmerking komend", "unknown":"onbeslist: meer informatie is nodig", "not_applicable":"niet van toepassing in deze regio"},
        "es": {"eligible":"posiblemente elegible", "not":"no elegible", "unknown":"sin determinar: se necesita más información", "not_applicable":"no aplicable en esta región"}}
    word = words.get(language, {}).get(outcome, "onbekend" if language == "nl" else "desconocido")
    if language == "hi": return f"आपकी दी गई जानकारी के आधार पर {name} के लिए परिणाम: {word}। यह सरकारी स्वीकृति की गारंटी नहीं है।"
    if language == "nl": return f"Op basis van uw informatie is het resultaat voor {name}: {word}. Dit garandeert geen overheidsgoedkeuring."
    return f"Según la información que proporcionaste, el resultado para {name} es: {word}. Esto no garantiza la aprobación del gobierno."


NL = {
 "age":("Leeftijd","Hoe oud bent u?"), "indian_citizen":("Indiaas staatsburgerschap","Bent u Indiaas staatsburger?"), "state":("Deelstaat","In welke deelstaat woont u?"), "occupation":("Beroep","Wat voor werk doet u?"),
 "income":("Jaarinkomen huishouden (₹)","Wat is het jaarlijkse gezinsinkomen in roepies?"), "bank":("Spaarrekening op eigen naam","Heeft u een spaarrekening op uw eigen naam?"),
 "income_tax":("Inkomstenbelasting betaald","Heeft u in het vorige belastingjaar inkomstenbelasting betaald?"), "land_record":("Bouwland geregistreerd","Staat landbouwgrond op naam van uw familie in de deelstaatregisters?"),
 "land_2019":("Grond vóór 1 februari 2019 of geërfd","Bezette uw familie de grond vóór 1 februari 2019, of heeft zij die later geërfd?"), "govt_service":("Uitgesloten overheidsdienst of pensioen","Ontvangt iemand in uw boerenfamilie een uitgesloten overheidspensioen of werkt diegene in een uitgesloten overheidsfunctie?"),
 "public_office":("Vermeld openbaar ambt","Heeft iemand in uw boerenfamilie een genoemd openbaar ambt bekleed?"), "professional":("Geregistreerd beroepsbeoefenaar","Werkt iemand in uw familie als geregistreerde beroepsbeoefenaar?"),
 "top20":("Top 20% in klas 12","Behoorde u in klas 12 tot de beste 20% van uw examenraad en vakgroep?"), "regular_course":("Reguliere opleiding aan erkende instelling","Volgt u een reguliere opleiding aan een erkende instelling?"),
 "other_scholarship":("Andere beurs of vrijstelling","Ontvangt u een andere beurs of vrijstelling van collegegeld?"), "new_enterprise":("Nieuw bedrijf starten","Gaat het om een nieuw bedrijf en niet om uitbreiding?"),
 "project_cost":("Voorgestelde projectkosten (₹)","Wat zijn de voorgestelde projectkosten in roepies?"), "manufacturing":("Productieproject","Is het voorgestelde bedrijf een productieproject?"),
 "education8":("Klas 8 afgerond","Heeft u ten minste klas 8 afgerond?"), "girl_child_cutoff":("Meisje geboren op of na 1 april 2023","Is het meisje geboren op of na 1 april 2023?"),
 "ration_card":("Categorie rantsoenkaart","Heeft het gezin een gele, oranje of andere rantsoenkaart?"), "family_planning":("Gezinsplanningsvoorwaarde","Kan het gezin waar vereist het bewijs van gezinsplanning overleggen?"),
 "family_planning_required":("Bewijs gezinsplanning vereist","Vereist deze fase van de regeling bewijs van gezinsplanning?"), "family_composition_eligible":("Gezinssamenstelling voldoet","Voldoet de gezinssamenstelling aan de voorwaarden voor één of twee meisjes?")}

ES = {
 "age":("Edad","¿Cuántos años tienes?"), "indian_citizen":("Ciudadanía india","¿Tienes ciudadanía india?"), "state":("Estado","¿En qué estado vives?"), "occupation":("Ocupación","¿A qué te dedicas?"),
 "income":("Ingreso familiar anual (₹)","¿Cuál es el ingreso familiar anual en rupias?"), "bank":("Cuenta de ahorro a tu nombre","¿Tienes una cuenta de ahorro a tu nombre?"),
 "income_tax":("Contribuyente de impuesto sobre la renta","¿Pagaste impuesto sobre la renta en el último año fiscal?"), "land_record":("Tierra cultivable registrada","¿La tierra cultivable figura a nombre de tu familia en los registros estatales?"),
 "land_2019":("Tierra antes del 1 de febrero de 2019 o heredada","¿Tu familia tenía esa tierra antes del 1 de febrero de 2019 o la heredó después?"), "govt_service":("Servicio público o pensión excluidos","¿Alguien de tu familia agricultora tiene un empleo público o una pensión excluidos?"),
 "public_office":("Cargo público indicado","¿Alguien de tu familia agricultora ha ocupado un cargo público incluido?"), "professional":("Profesional colegiado","¿Alguien de tu familia ejerce una profesión colegiada?"),
 "top20":("20% superior en clase 12","¿Estuviste entre el 20% superior de tu grupo y junta examinadora en clase 12?"), "regular_course":("Estudios regulares en institución reconocida","¿Cursas una carrera regular en una institución reconocida?"),
 "other_scholarship":("Otra beca o exención","¿Recibes otra beca o exención de matrícula?"), "new_enterprise":("Iniciar una nueva empresa","¿Es una empresa nueva y no una ampliación de otra existente?"),
 "project_cost":("Costo previsto del proyecto (₹)","¿Cuál es el costo previsto del proyecto en rupias?"), "manufacturing":("Proyecto de fabricación","¿La empresa propuesta es un proyecto de fabricación?"),
 "education8":("Aprobó la clase 8","¿Has aprobado al menos la clase 8?"), "girl_child_cutoff":("Niña nacida desde el 1 de abril de 2023","¿Nació la niña el 1 de abril de 2023 o después?"),
 "ration_card":("Categoría de tarjeta de racionamiento","¿La tarjeta familiar es amarilla, naranja u otra categoría?"), "family_planning":("Requisito de planificación familiar","Cuando corresponda, ¿puede la familia presentar el certificado requerido?"),
 "family_planning_required":("Se exige certificado de planificación familiar","¿Esta etapa del programa exige un certificado de planificación familiar?"), "family_composition_eligible":("Composición familiar admisible","¿La composición familiar cumple las condiciones de uno o dos hijos?")}


# Labels and questions for the later-added facts (generated from tools/facts_extra.json; keep both in sync).
_EXTRA = {
 "hi": {
  "gender": [
   "लिंग (वैकल्पिक)",
   "आपका लिंग क्या है? आप इसे खाली छोड़ सकते हैं; इसका उपयोग केवल महिलाओं के लिए आरक्षित योजनाओं में होता है।"
  ],
  "social_category": [
   "सामाजिक श्रेणी (वैकल्पिक)",
   "आप किस श्रेणी से हैं? आप इसे खाली छोड़ सकते हैं; इसका उपयोग केवल श्रेणी-आधारित पात्रता वाली योजनाओं में होता है।"
  ],
  "study_level": [
   "वर्तमान पढ़ाई का स्तर",
   "आप अभी क्या पढ़ रहे हैं?"
  ],
  "prev_marks_pct": [
   "पिछली परीक्षा में अंक (%)",
   "आपकी पिछली योग्यता परीक्षा में कितने प्रतिशत अंक आए?"
  ],
  "admitted_top_institution": [
   "योग्य संस्थान में प्रवेश",
   "क्या आपको किसी योग्य उच्च शिक्षा संस्थान में प्रवेश मिला है: NIRF के शीर्ष 100 में, 101 से 200 रैंक का राज्य संस्थान, या कोई केंद्रीय सरकारी संस्थान?"
  ],
  "land_hectares": [
   "जोत की भूमि (हेक्टेयर)",
   "आपके परिवार के पास कितने हेक्टेयर खेती योग्य भूमि है?"
  ],
  "land_status": [
   "भूमि से आपका संबंध",
   "जिस भूमि पर आप खेती करते हैं, क्या आप उसके मालिक, किरायेदार या बटाईदार हैं?"
  ],
  "notified_crop": [
   "अधिसूचित क्षेत्र में अधिसूचित फसल उगाते हैं",
   "क्या आप अपने क्षेत्र में इस मौसम में फसल बीमा के लिए अधिसूचित फसल उगाते हैं?"
  ],
  "social_security_member": [
   "NPS, ESIC या EPFO के सदस्य",
   "क्या आप राष्ट्रीय पेंशन प्रणाली, ESIC या EPFO के सदस्य हैं?"
  ],
  "pump_status": [
   "सिंचाई पंप की स्थिति",
   "आज आपके खेत की सिंचाई कैसे होती है?"
  ],
  "agri_infra_project": [
   "फसल-कटाई के बाद या कृषि बुनियादी ढांचा परियोजना",
   "क्या परियोजना फसल-कटाई के बाद की या सामुदायिक कृषि बुनियादी ढांचा परियोजना है (कोल्ड स्टोरेज, गोदाम, छँटाई, प्रसंस्करण आदि)?"
  ],
  "loan_defaulter": [
   "ऋण चूककर्ता",
   "क्या आप इस समय किसी बैंक ऋण में चूककर्ता हैं?"
  ],
  "bpl": [
   "गरीबी रेखा से नीचे का परिवार",
   "क्या आपका परिवार गरीबी रेखा से नीचे (BPL) की सूची में है?"
  ],
  "age_related_impairment": [
   "उम्र से जुड़ी अशक्तता",
   "क्या आपको उम्र से जुड़ी कोई अशक्तता है, जैसे कम दिखना, सुनने में कमी, दाँत गिरना या चलने में कठिनाई?"
  ],
  "receives_pension": [
   "पहले से वृद्धावस्था पेंशन मिल रही है",
   "क्या आपको पहले से सरकार से वृद्धावस्था पेंशन मिल रही है?"
  ],
  "retired_superannuation": [
   "सेवा से सेवानिवृत्त",
   "क्या आप सेवा से सेवानिवृत्त हो चुके हैं (अधिवर्षिता, स्वैच्छिक सेवानिवृत्ति या अन्य कारण से)?"
  ],
  "loan_amount": [
   "आवश्यक ऋण राशि (₹)",
   "आपको कितने रुपये का ऋण चाहिए?"
  ],
  "nonfarm_business": [
   "गैर-कृषि आय वाला व्यवसाय",
   "क्या व्यवसाय गैर-कृषि गतिविधि है, जैसे विनिर्माण, व्यापार या सेवाएँ?"
  ],
  "msme_registered": [
   "सूक्ष्म या लघु उद्यम",
   "क्या उद्यम सूक्ष्म या लघु उद्यम है (उदाहरण के लिए उद्यम पंजीकरण के साथ)?"
  ],
  "food_processing": [
   "खाद्य प्रसंस्करण इकाई",
   "क्या उद्यम खाद्य प्रसंस्करण इकाई है?"
  ],
  "dpiit_recognised": [
   "DPIIT से मान्यता प्राप्त स्टार्टअप",
   "क्या आपका स्टार्टअप स्टार्टअप इंडिया के तहत DPIIT से मान्यता प्राप्त है?"
  ],
  "years_incorporated": [
   "निगमन के बाद के वर्ष",
   "स्टार्टअप को निगमित हुए कितने वर्ष हुए हैं?"
  ],
  "agri_organisation": [
   "PACS, FPO या सहकारी समिति आवेदक",
   "क्या आप प्राथमिक कृषि ऋण समिति (PACS), किसान उत्पादक संगठन (FPO) या कृषि सहकारी समिति की ओर से आवेदन कर रहे हैं?"
  ],
  "repaid_tarun_loan": [
   "पहले का तरुण ऋण चुकाया",
   "क्या आपने तरुण श्रेणी का मुद्रा ऋण (₹5 लाख से ₹10 लाख) लिया था और उसे पूरी तरह चुका दिया है?"
  ],
  "prior_govt_funding_over_10L": [
   "पहले ₹10 लाख से अधिक सरकारी सहायता मिली",
   "क्या आपको केंद्र या राज्य सरकार की किसी योजना से पहले ही ₹10 लाख से अधिक की वित्तीय सहायता मिल चुकी है?"
  ]
 },
 "nl": {
  "gender": [
   "Geslacht (optioneel)",
   "Wat is uw geslacht? U mag dit leeg laten; het wordt alleen gebruikt voor regelingen die voor vrouwen zijn gereserveerd."
  ],
  "social_category": [
   "Sociale categorie (optioneel)",
   "Tot welke categorie behoort u? U mag dit leeg laten; het wordt alleen gebruikt voor regelingen met categoriegebonden voorwaarden."
  ],
  "study_level": [
   "Huidig studieniveau",
   "Wat studeert u nu?"
  ],
  "prev_marks_pct": [
   "Cijfers laatste examen (%)",
   "Welk percentage hebt u behaald bij uw laatste kwalificerende examen?"
  ],
  "admitted_top_institution": [
   "Toegelaten tot een kwalificerende instelling",
   "Bent u toegelaten tot een kwalificerende instelling voor hoger onderwijs: een instelling in de NIRF top 100, een staatsinstelling op plaats 101 tot 200 of een centrale overheidsinstelling?"
  ],
  "land_hectares": [
   "Grond in bezit (hectare)",
   "Hoeveel hectare bebouwbare grond heeft uw gezin in bezit?"
  ],
  "land_status": [
   "Uw relatie tot het land",
   "Bent u eigenaar, pachter of deelpachter van het land dat u bewerkt?"
  ],
  "notified_crop": [
   "Teelt een aangewezen gewas in een aangewezen gebied",
   "Teelt u dit seizoen in uw gebied een gewas dat is aangewezen voor oogstverzekering?"
  ],
  "social_security_member": [
   "Lid van NPS, ESIC of EPFO",
   "Bent u lid van het National Pension System, ESIC of EPFO?"
  ],
  "pump_status": [
   "Situatie irrigatiepomp",
   "Hoe wordt uw land momenteel bewaterd?"
  ],
  "agri_infra_project": [
   "Project voor naoogst of landbouwinfrastructuur",
   "Is het project een naoogstproject of een gemeenschappelijk landbouwinfrastructuurproject (koelopslag, magazijn, sorteren, verwerking enzovoort)?"
  ],
  "loan_defaulter": [
   "Wanbetaler op een lening",
   "Bent u momenteel wanbetaler op een banklening?"
  ],
  "bpl": [
   "Huishouden onder de armoedegrens",
   "Staat uw huishouden op de lijst Below Poverty Line (BPL)?"
  ],
  "age_related_impairment": [
   "Leeftijdsgebonden beperking",
   "Hebt u een leeftijdsgebonden beperking, zoals slecht zicht, gehoorverlies, tandverlies of verminderde mobiliteit?"
  ],
  "receives_pension": [
   "Ontvangt al een ouderdomspensioen",
   "Ontvangt u al een ouderdomspensioen van de overheid?"
  ],
  "retired_superannuation": [
   "Gepensioneerd uit dienst",
   "Bent u uit dienst gegaan (wegens pensionering, vrijwillig vertrek of anderszins)?"
  ],
  "loan_amount": [
   "Benodigd leenbedrag (₹)",
   "Hoeveel lening hebt u nodig, in roepies?"
  ],
  "nonfarm_business": [
   "Niet-agrarisch bedrijf met inkomsten",
   "Is het bedrijf een niet-agrarische activiteit, zoals productie, handel of diensten?"
  ],
  "msme_registered": [
   "Micro- of kleine onderneming",
   "Is de onderneming een micro- of kleine onderneming (bijvoorbeeld met Udyam-registratie)?"
  ],
  "food_processing": [
   "Voedselverwerkende eenheid",
   "Is de onderneming een voedselverwerkende eenheid?"
  ],
  "dpiit_recognised": [
   "Door DPIIT erkende startup",
   "Is uw startup erkend door DPIIT onder Startup India?"
  ],
  "years_incorporated": [
   "Jaren sinds oprichting",
   "Hoeveel jaar geleden is de startup opgericht?"
  ],
  "agri_organisation": [
   "Aanvrager PACS, FPO of coöperatie",
   "Vraagt u aan namens een primaire landbouwkredietvereniging (PACS), een boerenproducentenorganisatie (FPO) of een landbouwcoöperatie?"
  ],
  "repaid_tarun_loan": [
   "Eerdere Tarun-lening afgelost",
   "Hebt u een Mudra-lening in de Tarun-categorie (₹5 lakh tot ₹10 lakh) genomen en volledig afgelost?"
  ],
  "prior_govt_funding_over_10L": [
   "Eerder meer dan ₹10 lakh overheidssteun gekregen",
   "Hebt u al meer dan ₹10 lakh financiële steun gekregen uit een regeling van de centrale of een deelstaatoverheid?"
  ]
 },
 "es": {
  "gender": [
   "Género (opcional)",
   "¿Cuál es tu género? Puedes dejarlo en blanco; solo lo usan los programas reservados para mujeres."
  ],
  "social_category": [
   "Categoría social (opcional)",
   "¿A qué categoría perteneces? Puedes dejarlo en blanco; solo lo usan los programas con requisitos según la categoría."
  ],
  "study_level": [
   "Nivel de estudios actual",
   "¿Qué estás estudiando ahora?"
  ],
  "prev_marks_pct": [
   "Calificación del último examen (%)",
   "¿Qué porcentaje obtuviste en tu último examen de acceso?"
  ],
  "admitted_top_institution": [
   "Admitido en una institución que cumple los requisitos",
   "¿Te han admitido en una institución de educación superior que cumpla los requisitos: una del top 100 del NIRF, una estatal clasificada del 101 al 200 o cualquier institución del gobierno central?"
  ],
  "land_hectares": [
   "Tierra que posee (hectáreas)",
   "¿Cuántas hectáreas de tierra cultivable posee tu familia?"
  ],
  "land_status": [
   "Tu relación con la tierra",
   "¿Eres propietario, arrendatario o aparcero de la tierra que cultivas?"
  ],
  "notified_crop": [
   "Cultiva un cultivo notificado en una zona notificada",
   "¿Cultivas en tu zona esta temporada un cultivo notificado para el seguro agrario?"
  ],
  "social_security_member": [
   "Afiliado a NPS, ESIC o EPFO",
   "¿Estás afiliado al Sistema Nacional de Pensiones (NPS), a ESIC o a EPFO?"
  ],
  "pump_status": [
   "Situación de la bomba de riego",
   "¿Cómo se riega hoy tu explotación?"
  ],
  "agri_infra_project": [
   "Proyecto poscosecha o de infraestructura agrícola",
   "¿El proyecto es poscosecha o de infraestructura agrícola comunitaria (cámara frigorífica, almacén, clasificación, procesamiento, etc.)?"
  ],
  "loan_defaulter": [
   "Moroso en un préstamo",
   "¿Estás actualmente en mora en algún préstamo bancario?"
  ],
  "bpl": [
   "Hogar bajo el umbral de pobreza",
   "¿Tu hogar figura en la lista de hogares bajo el umbral de pobreza (BPL)?"
  ],
  "age_related_impairment": [
   "Deficiencia relacionada con la edad",
   "¿Tienes alguna deficiencia relacionada con la edad, como baja visión, pérdida de audición, pérdida de dientes o movilidad reducida?"
  ],
  "receives_pension": [
   "Ya recibe una pensión de vejez",
   "¿Ya recibes una pensión de vejez del gobierno?"
  ],
  "retired_superannuation": [
   "Jubilado del servicio",
   "¿Te has jubilado del servicio (por edad, jubilación voluntaria u otro motivo)?"
  ],
  "loan_amount": [
   "Importe del préstamo necesario (₹)",
   "¿Cuánto préstamo necesitas, en rupias?"
  ],
  "nonfarm_business": [
   "Negocio no agrícola que genera ingresos",
   "¿El negocio es una actividad no agrícola, como fabricación, comercio o servicios?"
  ],
  "msme_registered": [
   "Microempresa o pequeña empresa",
   "¿La empresa es una microempresa o pequeña empresa (por ejemplo, con registro Udyam)?"
  ],
  "food_processing": [
   "Unidad de procesamiento de alimentos",
   "¿La empresa es una unidad de procesamiento de alimentos?"
  ],
  "dpiit_recognised": [
   "Startup reconocida por DPIIT",
   "¿Tu startup está reconocida por el DPIIT en el marco de Startup India?"
  ],
  "years_incorporated": [
   "Años desde la constitución",
   "¿Hace cuántos años se constituyó la startup?"
  ],
  "agri_organisation": [
   "Solicitante PACS, FPO o cooperativa",
   "¿Solicitas en nombre de una sociedad primaria de crédito agrícola (PACS), una organización de productores agrícolas (FPO) o una cooperativa agrícola?"
  ],
  "repaid_tarun_loan": [
   "Devolvió un préstamo Tarun anterior",
   "¿Has tomado un préstamo Mudra de nivel Tarun (de ₹5 lakh a ₹10 lakh) y lo has devuelto por completo?"
  ],
  "prior_govt_funding_over_10L": [
   "Recibió más de ₹10 lakh de ayuda pública anterior",
   "¿Ya has recibido más de ₹10 lakh de apoyo financiero de algún programa del gobierno central o estatal?"
  ]
 }
}
for _t, _x in ((HI, _EXTRA['hi']), (NL, _EXTRA['nl']), (ES, _EXTRA['es'])):
    _t.update({k: tuple(v) for k, v in _x.items()})
