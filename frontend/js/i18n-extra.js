/* Extra UI strings and templated sentences for Hindi, Dutch and Spanish, plus the lookup used by every page.
   Rows are [English, Hindi, Dutch, Spanish]. Scheme titles, quoted rule clauses and the regression-case notes stay in
   their source language on purpose; everything the interface itself says is translated here or in i18n.js. */
(function () {
  var L = window.ENL_LOCALES = window.ENL_LOCALES || { en: {}, hi: {}, nl: {}, es: {} };
  ["hi", "nl", "es"].forEach(function (l) { L[l] = L[l] || {}; });

  var ROWS = [
    /* header and page names */
    ["Prepare My Application", "मेरा आवेदन तैयार करें", "Aanvraag voorbereiden", "Preparar mi solicitud"],
    ["Prepare my application →", "मेरा आवेदन तैयार करें →", "Mijn aanvraag voorbereiden →", "Preparar mi solicitud →"],
    ["Prepare My Application · EnlaziaIQ", "मेरा आवेदन तैयार करें · EnlaziaIQ", "Aanvraag voorbereiden · EnlaziaIQ", "Preparar mi solicitud · EnlaziaIQ"],
    ["Prepare my", "अपना आवेदन", "Bereid mijn", "Prepara mi"],
    ["application.", "तैयार करें।", "aanvraag voor.", "solicitud."],
    ["Find My", "मेरे", "Mijn", "Encuentra mis"],
    ["supported", "समर्थित", "onderbouwd", "respaldada"],
    ["blocked", "रोका गया", "geblokkeerd", "bloqueada"],
    ["unclear", "अस्पष्ट", "onduidelijk", "poco clara"],
    ["No rule can promise approval. The government authority decides.", "कोई नियम मंज़ूरी का वादा नहीं कर सकता। फ़ैसला सरकारी प्राधिकारी करता है।", "Geen regel kan goedkeuring beloven. De overheidsinstantie beslist.", "Ninguna regla puede prometer la aprobación. Decide la autoridad del gobierno."],
    ["This claim is outside what the proof trace can check.", "यह दावा प्रमाण ट्रेस की जाँच के दायरे से बाहर है।", "Deze claim valt buiten wat de bewijstrace kan controleren.", "Esta afirmación queda fuera de lo que la traza de pruebas puede comprobar."],
    ["The outcome is Unknown because facts are missing.", "नतीजा अज्ञात है क्योंकि कुछ तथ्य गायब हैं।", "De uitkomst is Onbekend omdat gegevens ontbreken.", "El resultado es Desconocido porque faltan datos."],
    ["FALSE. This condition is not met.", "गलत। यह शर्त पूरी नहीं है।", "ONWAAR. Aan deze voorwaarde is niet voldaan.", "FALSO. Este requisito no se cumple."],
    ["UNKNOWN. We ask for income instead of guessing.", "अज्ञात। हम अंदाज़ा लगाने के बजाय आय पूछते हैं।", "ONBEKEND. We vragen naar het inkomen in plaats van te gokken.", "DESCONOCIDO. Preguntamos por los ingresos en lugar de suponer."],
    ["Language", "भाषा", "Taal", "Idioma"],
    ["What stands between you and this scheme/yojana.", "आपके और इस योजना के बीच क्या अड़चन है।", "Wat er tussen u en deze regeling staat.", "Qué te separa de este programa."],
    ["Next step: Prepare My Application", "अगला कदम: मेरा आवेदन तैयार करें", "Volgende stap: Aanvraag voorbereiden", "Siguiente paso: Preparar mi solicitud"],
    ["Your details carry over. There you get a combined papers checklist, a certificate mismatch check and draft letters.", "आपका विवरण वहाँ साथ जाता है। वहाँ आपको कागज़ों की एक संयुक्त सूची, प्रमाणपत्र में बेमेल की जाँच और पत्रों के मसौदे मिलते हैं।", "Uw gegevens gaan mee. Daar krijgt u een gecombineerde papierenchecklist, een controle op certificaatverschillen en conceptbrieven.", "Tus datos se trasladan. Allí obtienes una lista combinada de documentos, una comprobación de discrepancias del certificado y borradores de cartas."],
    ["This demo has 26 schemes/yojanas in India, reviewed by the team, for farmers, students, senior citizens and entrepreneurs. People and sample documents are made up. When AI is switched on, your text is sent to Google's Gemini, so do not enter real personal details.", "इस डेमो में भारत की 26 योजनाएं हैं, जिन्हें टीम ने जाँचा है, किसानों, विद्यार्थियों, वरिष्ठ नागरिकों और उद्यमियों के लिए। लोग और नमूना दस्तावेज़ काल्पनिक हैं। AI चालू होने पर आपका लिखा Google के Gemini को भेजा जाता है, इसलिए असली निजी जानकारी न डालें।", "Deze demo bevat 26 regelingen in India, door het team beoordeeld, voor boeren, studenten, senioren en ondernemers. Personen en voorbeelddocumenten zijn verzonnen. Als AI aanstaat, wordt uw tekst naar Google Gemini gestuurd; voer dus geen echte persoonsgegevens in.", "Esta demostración incluye 26 programas de India, revisados por el equipo, para agricultores, estudiantes, personas mayores y emprendedores. Las personas y los documentos de ejemplo son inventados. Cuando la IA está activada, tu texto se envía a Gemini de Google, así que no escribas datos personales reales."],
    ["Home", "होम", "Home", "Inicio"],
    ["How it works", "कैसे काम करता है", "Hoe het werkt", "Cómo funciona"],
    ["Is it safe?", "क्या यह सुरक्षित है?", "Is het veilig?", "¿Es seguro?"],
    ["Technology", "तकनीक", "Technologie", "Tecnología"],
    ["Find My Benefits", "मेरे लाभ खोजें", "Mijn regelingen vinden", "Encontrar mis beneficios"],
    ["Dark", "डार्क", "Donker", "Oscuro"],
    ["Light", "लाइट", "Licht", "Claro"],
    ["India", "भारत", "India", "India"],
    ["Country coverage", "देश कवरेज", "Landendekking", "Cobertura por países"],
    ["EnlaziaIQ · Preliminary guidance, not an official determination", "EnlaziaIQ · प्रारंभिक मार्गदर्शन, आधिकारिक निर्णय नहीं", "EnlaziaIQ · Voorlopige begeleiding, geen officieel besluit", "EnlaziaIQ · Orientación preliminar, no una resolución oficial"],
    ["Students, a farmer, a senior citizen and an entrepreneur looking at EnlaziaIQ scheme matches on a laptop", "विद्यार्थी, एक किसान, एक वरिष्ठ नागरिक और एक उद्यमी लैपटॉप पर EnlaziaIQ की योजना-मिलान देख रहे हैं", "Studenten, een boer, een senior en een ondernemer bekijken EnlaziaIQ-regelingen op een laptop", "Estudiantes, un agricultor, una persona mayor y un emprendedor miran coincidencias de programas de EnlaziaIQ en un portátil"],
    ["Links between you and schemes", "आपके और योजनाओं के बीच संबंध", "Verbanden tussen u en regelingen", "Vínculos entre tú y los programas"],
    [". Tap to close.", "। बंद करने के लिए दबाएँ।", ". Tik om te sluiten.", ". Toca para cerrar."],

    /* home */
    ["EnlaziaIQ?", "EnlaziaIQ क्या है?", "EnlaziaIQ?", "EnlaziaIQ?"],
    ["EnlaziaIQ helps you find government schemes/yojanas you may get. Tell us about yourself, and we show which ones fit, why, what is missing, and whether your papers are ready.", "EnlaziaIQ आपको वे सरकारी योजनाएं खोजने में मदद करता है जो आपको मिल सकती हैं। अपने बारे में बताइए, हम दिखाएंगे कि कौन-सी योजना आपके लिए ठीक है, क्यों, क्या कमी है और आपके कागज़ तैयार हैं या नहीं।", "EnlaziaIQ helpt u overheidsregelingen te vinden waarvoor u mogelijk in aanmerking komt. Vertel iets over uzelf en wij tonen welke regelingen passen, waarom, wat ontbreekt en of uw papieren klaar zijn.", "EnlaziaIQ te ayuda a encontrar programas del gobierno a los que podrías acceder. Cuéntanos sobre ti y te mostramos cuáles encajan, por qué, qué falta y si tus documentos están listos."],
    ["Hard to find", "ढूँढना कठिन", "Moeilijk te vinden", "Difícil de encontrar"],
    ["Schemes/yojanas are spread over many websites and PDFs. Most people don't know what to search for.", "योजनाएं कई वेबसाइटों और PDF में बिखरी हैं। ज़्यादातर लोगों को पता ही नहीं होता कि क्या खोजें।", "Regelingen staan verspreid over veel websites en pdf's. De meeste mensen weten niet waarnaar ze moeten zoeken.", "Los programas están repartidos en muchas webs y PDF. La mayoría no sabe qué buscar."],
    ["Hard to understand", "समझना कठिन", "Moeilijk te begrijpen", "Difícil de entender"],
    ["Rules about age, income, place and work are written in difficult language. Even a confident chatbot can get them wrong.", "आयु, आय, स्थान और काम से जुड़े नियम कठिन भाषा में लिखे होते हैं। आत्मविश्वास से बोलने वाला चैटबॉट भी इनमें गलती कर सकता है।", "Regels over leeftijd, inkomen, woonplaats en werk zijn in moeilijke taal geschreven. Zelfs een zelfverzekerde chatbot kan ze verkeerd begrijpen.", "Las reglas sobre edad, ingresos, lugar y trabajo están escritas en un lenguaje difícil. Incluso un chatbot muy seguro puede equivocarse."],
    ["Eligible is not the same as ready", "पात्र होना और तैयार होना एक बात नहीं", "In aanmerking komen is niet hetzelfde als klaar zijn", "Ser elegible no es lo mismo que estar listo"],
    ["An old certificate, a missing stamp or a different name can stop your application even when you qualify.", "पुराना प्रमाणपत्र, गायब मुहर या अलग नाम पात्र होने पर भी आपका आवेदन रोक सकते हैं।", "Een oud certificaat, een ontbrekende stempel of een andere naam kan uw aanvraag tegenhouden, ook als u in aanmerking komt.", "Un certificado antiguo, un sello que falta o un nombre distinto pueden frenar tu solicitud aunque cumplas los requisitos."],
    ["Write a few lines in your own words.", "अपने शब्दों में कुछ पंक्तियाँ लिखिए।", "Schrijf een paar regels in uw eigen woorden.", "Escribe unas líneas con tus propias palabras."],
    ["We show schemes/yojanas that may suit you, and why.", "हम वे योजनाएं दिखाते हैं जो आपके लिए उपयुक्त हो सकती हैं, और क्यों।", "Wij tonen regelingen die bij u kunnen passen, en waarom.", "Te mostramos los programas que pueden encajar contigo y por qué."],
    ["We check your documents before you apply.", "आवेदन से पहले हम आपके दस्तावेज़ जाँचते हैं।", "Wij controleren uw documenten voordat u een aanvraag indient.", "Revisamos tus documentos antes de que solicites."],
    ["Farmers, students, senior citizens, small-business owners and families looking for support.", "सहायता खोज रहे किसान, विद्यार्थी, वरिष्ठ नागरिक, छोटे व्यवसायी और परिवार।", "Boeren, studenten, senioren, kleine ondernemers en gezinnen die steun zoeken.", "Agricultores, estudiantes, personas mayores, pequeños empresarios y familias que buscan apoyo."],
    ["NGOs, universities, banks, CSR teams and help centres can use the same engine to help many people at once. Bulk screening, readiness checks, case dashboards and an API are on the roadmap.", "NGO, विश्वविद्यालय, बैंक, CSR टीमें और सहायता केंद्र इसी इंजन से एक साथ कई लोगों की मदद कर सकते हैं। थोक जाँच, तैयारी की जाँच, केस डैशबोर्ड और API योजना में हैं।", "Ngo's, universiteiten, banken, CSR-teams en hulpcentra kunnen dezelfde engine gebruiken om veel mensen tegelijk te helpen. Bulkscreening, gereedheidscontroles, dossierdashboards en een API staan op de roadmap.", "ONG, universidades, bancos, equipos de RSC y centros de ayuda pueden usar el mismo motor para ayudar a muchas personas a la vez. El cribado masivo, las comprobaciones de preparación, los paneles de casos y una API están en la hoja de ruta."],
    ["Built to say", "कहने के लिए बना", "Gebouwd om te zeggen", "Hecho para decir"],
    ["\"I don't know\"", "\"मुझे नहीं पता\"", "\"Ik weet het niet\"", "\"No lo sé\""],
    ["When we are not sure, we say so. Rules decide your result, not the AI, and nothing here is a promise of approval.", "जब हमें पक्का पता नहीं होता, हम साफ़ कहते हैं। नतीजा नियम तय करते हैं, AI नहीं, और यहाँ कुछ भी मंज़ूरी का वादा नहीं है।", "Als we het niet zeker weten, zeggen we dat. Regels bepalen uw uitkomst, niet de AI, en niets hier is een belofte van goedkeuring.", "Cuando no estamos seguros, lo decimos. Las reglas deciden tu resultado, no la IA, y nada aquí es una promesa de aprobación."],
    ["I don't know", "मुझे नहीं पता", "Ik weet het niet", "No lo sé"],
    ["Here is what we do, and what we do not promise.", "हम क्या करते हैं, और क्या वादा नहीं करते।", "Dit doen we, en dit beloven we niet.", "Esto es lo que hacemos y lo que no prometemos."],

    /* how it works */
    ["Follow Ramesh, an example farmer, through five steps. Tap a step.", "रमेश, एक उदाहरण किसान, के साथ पाँच चरण देखिए। किसी चरण को दबाइए।", "Volg Ramesh, een voorbeeldboer, door vijf stappen. Tik op een stap.", "Sigue a Ramesh, un agricultor de ejemplo, en cinco pasos. Toca un paso."],
    ["Step 4", "चरण 4", "Stap 4", "Paso 4"],
    ["Step 5", "चरण 5", "Stap 5", "Paso 5"],
    ["Tell us", "बताइए", "Vertel", "Cuéntanos"],
    ["Match", "मिलान", "Koppel", "Empareja"],
    ["Prove", "प्रमाण", "Bewijs", "Comprueba"],
    ["Prepare", "तैयारी", "Bereid voor", "Prepara"],
    ["Improve", "सुधार", "Verbeter", "Mejora"],
    ["You tell us about yourself", "आप अपने बारे में बताते हैं", "U vertelt ons over uzelf", "Tú nos cuentas sobre ti"],
    ["Goes in", "क्या दिया जाता है", "Invoer", "Entrada"],
    ["A few simple lines about you.", "आपके बारे में कुछ सरल पंक्तियाँ।", "Een paar eenvoudige regels over uzelf.", "Unas líneas sencillas sobre ti."],
    ["What happens", "क्या होता है", "Wat gebeurt er", "Qué ocurre"],
    ["We turn your words into facts, like age 38, family income ₹2,50,000, land in your name. You can correct any of them.", "हम आपके शब्दों को तथ्यों में बदलते हैं, जैसे आयु 38, पारिवारिक आय ₹2,50,000, ज़मीन आपके नाम पर। आप इनमें से कोई भी सुधार सकते हैं।", "Wij zetten uw woorden om in gegevens, zoals leeftijd 38, gezinsinkomen ₹2,50,000, land op uw naam. U kunt elk gegeven corrigeren.", "Convertimos tus palabras en datos, como edad 38, ingreso familiar ₹2,50,000, tierra a tu nombre. Puedes corregir cualquiera."],
    ["Safeguard", "सुरक्षा उपाय", "Waarborg", "Salvaguarda"],
    ["The tool only reads. You confirm.", "टूल केवल पढ़ता है। पुष्टि आप करते हैं।", "De tool leest alleen. U bevestigt.", "La herramienta solo lee. Tú confirmas."],
    ["\"I am a 38 year old farmer in Maharashtra. Income is 2.5 lakh. Land is in my name.\" → age: 38 → work: Farmer → income: 250000 → land in your name: yes", "\"मैं महाराष्ट्र का 38 वर्षीय किसान हूँ। आय 2.5 लाख है। ज़मीन मेरे नाम पर है।\" → आयु: 38 → काम: किसान → आय: 250000 → ज़मीन आपके नाम पर: हाँ", "\"Ik ben een boer van 38 in Maharashtra. Inkomen is 2,5 lakh. Het land staat op mijn naam.\" → leeftijd: 38 → werk: boer → inkomen: 250000 → land op uw naam: ja", "\"Soy agricultor de 38 años en Maharashtra. Los ingresos son 2,5 lakh. La tierra está a mi nombre.\" → edad: 38 → trabajo: agricultor → ingresos: 250000 → tierra a tu nombre: sí"],
    ["We check each condition", "हम हर शर्त जाँचते हैं", "Wij controleren elke voorwaarde", "Comprobamos cada requisito"],
    ["Your facts and the rules of the scheme/yojana.", "आपके तथ्य और योजना के नियम।", "Uw gegevens en de regels van de regeling.", "Tus datos y las reglas del programa."],
    ["Each condition is marked Met, Not met or Need more info. One Not met means not eligible. If nothing is Not met but something needs info, we ask you.", "हर शर्त पर \"पूरी\", \"पूरी नहीं\" या \"और जानकारी चाहिए\" लिखा जाता है। एक भी \"पूरी नहीं\" का मतलब पात्र नहीं। अगर कोई \"पूरी नहीं\" नहीं है पर कुछ जानकारी बाकी है, तो हम आपसे पूछते हैं।", "Elke voorwaarde krijgt Voldaan, Niet voldaan of Meer info nodig. Eén keer Niet voldaan betekent niet in aanmerking. Is niets Niet voldaan maar ontbreekt er info, dan vragen wij het u.", "Cada requisito se marca como Cumplido, No cumplido o Falta información. Un No cumplido significa no elegible. Si no hay ninguno pero falta algún dato, te lo preguntamos."],
    ["Fixed rules decide, never the AI.", "नियम तय करते हैं, कभी AI नहीं।", "Vaste regels beslissen, nooit de AI.", "Deciden reglas fijas, nunca la IA."],
    ["Age 18 to 40 Met Has a bank account Met Not an income-tax payer Met Result: ELIGIBLE", "आयु 18 से 40 — पूरी\nबैंक खाता है — पूरी\nआयकरदाता नहीं — पूरी\n\nनतीजा: पात्र", "Leeftijd 18 tot 40 — voldaan\nHeeft een bankrekening — voldaan\nGeen belastingbetaler — voldaan\n\nResultaat: IN AANMERKING", "Edad de 18 a 40 — cumplido\nTiene cuenta bancaria — cumplido\nNo paga impuesto sobre la renta — cumplido\n\nResultado: ELEGIBLE"],
    ["Every answer shows why", "हर उत्तर कारण दिखाता है", "Elk antwoord toont waarom", "Cada respuesta muestra el porqué"],
    ["The conditions we checked.", "हमने जो शर्तें जाँचीं।", "De voorwaarden die wij controleerden.", "Los requisitos que comprobamos."],
    ["For each one we show your fact, the official rule and its version. AI explanations are checked against this record.", "हर शर्त के लिए हम आपका तथ्य, आधिकारिक नियम और उसका संस्करण दिखाते हैं। AI के स्पष्टीकरण इसी रिकॉर्ड से जाँचे जाते हैं।", "Bij elke voorwaarde tonen wij uw gegeven, de officiële regel en de versie ervan. AI-uitleg wordt met dit dossier vergeleken.", "Para cada uno mostramos tu dato, la regla oficial y su versión. Las explicaciones de la IA se contrastan con este registro."],
    ["An answer without proof is blocked.", "बिना प्रमाण का उत्तर रोक दिया जाता है।", "Een antwoord zonder bewijs wordt geblokkeerd.", "Una respuesta sin pruebas se bloquea."],
    ["Condition Not an income-tax payer Your fact income tax: No (told by you) Official rule Guidelines §4.1(b)(v) Result Met", "शर्त            आयकरदाता नहीं\nआपका तथ्य       आयकर: नहीं (आपने बताया)\nआधिकारिक नियम   Guidelines §4.1(b)(v)\nनतीजा           पूरी", "Voorwaarde     Geen belastingbetaler\nUw gegeven     inkomstenbelasting: nee (door u opgegeven)\nOfficiële regel Guidelines §4.1(b)(v)\nResultaat      Voldaan", "Requisito       No paga impuesto sobre la renta\nTu dato         impuesto: no (lo indicaste tú)\nRegla oficial   Guidelines §4.1(b)(v)\nResultado       Cumplido"],
    ["We check your papers separately", "हम आपके कागज़ अलग से जाँचते हैं", "Wij controleren uw papieren apart", "Revisamos tus documentos por separado"],
    ["A certificate and the facts you confirmed.", "एक प्रमाणपत्र और वे तथ्य जिनकी आपने पुष्टि की।", "Een certificaat en de gegevens die u bevestigde.", "Un certificado y los datos que confirmaste."],
    ["We check the date, who issued it, signature, stamp, name and income. If we are unsure about a field, you confirm it.", "हम तारीख़, जारी करने वाला, हस्ताक्षर, मुहर, नाम और आय जाँचते हैं। किसी जानकारी पर संदेह हो तो आप पुष्टि करते हैं।", "Wij controleren de datum, wie het afgaf, handtekening, stempel, naam en inkomen. Twijfelen we over een veld, dan bevestigt u het.", "Comprobamos la fecha, quién lo emitió, la firma, el sello, el nombre y los ingresos. Si dudamos de un campo, lo confirmas tú."],
    ["Being eligible and being ready are two different answers.", "पात्र होना और तैयार होना दो अलग उत्तर हैं।", "In aanmerking komen en klaar zijn zijn twee verschillende antwoorden.", "Ser elegible y estar listo son dos respuestas distintas."],
    ["Eligible: YES Papers: NEEDS ATTENTION ✗ certificate too old ✗ office stamp not found ✗ name differs", "पात्र: हाँ\nकागज़: ध्यान चाहिए\n\n✗ प्रमाणपत्र बहुत पुराना\n✗ कार्यालय की मुहर नहीं मिली\n✗ नाम अलग है", "In aanmerking: JA\nPapieren: AANDACHT NODIG\n\n✗ certificaat te oud\n✗ kantoorstempel niet gevonden\n✗ naam verschilt", "Elegible: SÍ\nDocumentos: REQUIEREN ATENCIÓN\n\n✗ certificado demasiado antiguo\n✗ sello de la oficina no encontrado\n✗ el nombre difiere"],
    ["Mistakes become tests", "गलतियाँ टेस्ट बनती हैं", "Fouten worden tests", "Los errores se convierten en pruebas"],
    ["A problem someone reports, reviewed by a person.", "कोई समस्या बताता है, और एक व्यक्ति उसकी समीक्षा करता है।", "Een gemeld probleem, beoordeeld door een mens.", "Un problema que alguien comunica, revisado por una persona."],
    ["A confirmed mistake is saved as a test. If a future change brings it back, the release is stopped.", "पुष्ट गलती को टेस्ट के रूप में सहेजा जाता है। अगर कोई भावी बदलाव उसे वापस लाए, तो रिलीज़ रोक दी जाती है।", "Een bevestigde fout wordt als test opgeslagen. Brengt een latere wijziging haar terug, dan wordt de release gestopt.", "Un error confirmado se guarda como prueba. Si un cambio futuro lo reintroduce, se detiene el lanzamiento."],
    ["A report alone is never treated as proof.", "केवल रिपोर्ट को कभी प्रमाण नहीं माना जाता।", "Een melding alleen geldt nooit als bewijs.", "Un aviso por sí solo nunca se trata como prueba."],
    ["TEST RG-001: income exactly on the limit expected: eligible got: not eligible RELEASE BLOCKED", "टेस्ट RG-001: आय ठीक सीमा पर\nअपेक्षित: पात्र\nमिला: पात्र नहीं\n\nरिलीज़ रोकी गई", "TEST RG-001: inkomen precies op de grens\nverwacht: in aanmerking\nkreeg: niet in aanmerking\n\nRELEASE GEBLOKKEERD", "PRUEBA RG-001: ingresos exactamente en el límite\nesperado: elegible\nobtenido: no elegible\n\nLANZAMIENTO BLOQUEADO"],

    /* is it safe */
    ["Rules decide", "नियम तय करते हैं", "Regels beslissen", "Deciden las reglas"],
    ["AI helps read and explain. It cannot change an eligibility result.", "AI पढ़ने और समझाने में मदद करता है। वह पात्रता का नतीजा नहीं बदल सकता।", "AI helpt lezen en uitleggen. Het kan een uitkomst niet veranderen.", "La IA ayuda a leer y explicar. No puede cambiar un resultado de elegibilidad."],
    ["Papers are checked, not authenticated", "कागज़ों की जाँच होती है, प्रामाणिकता की पुष्टि नहीं", "Papieren worden gecontroleerd, niet geauthenticeerd", "Los documentos se revisan, no se autentican"],
    ["We look at the visible fields. Only the issuing office can confirm a certificate is genuine.", "हम केवल दिखने वाली जानकारी देखते हैं। प्रमाणपत्र असली है या नहीं, यह केवल जारी करने वाला कार्यालय बता सकता है।", "Wij kijken naar de zichtbare velden. Alleen het uitgevende kantoor kan bevestigen dat een certificaat echt is.", "Miramos los campos visibles. Solo la oficina emisora puede confirmar que un certificado es auténtico."],
    ["No promise of approval", "मंज़ूरी का कोई वादा नहीं", "Geen belofte van goedkeuring", "Sin promesa de aprobación"],
    ["Approval and payment stay with the government department.", "मंज़ूरी और भुगतान सरकारी विभाग के पास ही रहते हैं।", "Goedkeuring en betaling blijven bij de overheidsinstantie.", "La aprobación y el pago siguen en manos del departamento del gobierno."],
    ["Made to grow", "बढ़ने के लिए बना", "Gebouwd om te groeien", "Hecho para crecer"],
    ["India comes first. Another country can be added to the same engine as a new set of rules.", "पहले भारत। उसी इंजन में नियमों के नए सेट के रूप में कोई और देश जोड़ा जा सकता है।", "India komt eerst. Een ander land kan als nieuwe set regels aan dezelfde engine worden toegevoegd.", "Primero India. Otro país puede añadirse al mismo motor como un nuevo conjunto de reglas."],
    ["Your information", "आपकी जानकारी", "Uw gegevens", "Tu información"],
    ["This demo uses made-up people. Uploaded images are read in memory and discarded. Saved records need your consent and are deleted automatically after a set time. When AI is switched on, your text is sent to Google's Gemini, so do not enter real personal details.", "यह डेमो काल्पनिक लोगों का उपयोग करता है। अपलोड की गई तस्वीरें मेमोरी में पढ़कर हटा दी जाती हैं। सहेजे गए रिकॉर्ड के लिए आपकी सहमति ज़रूरी है और वे तय समय बाद अपने-आप हट जाते हैं। AI चालू होने पर आपका लिखा Google के Gemini को भेजा जाता है, इसलिए असली निजी जानकारी न डालें।", "Deze demo gebruikt fictieve personen. Geüploade afbeeldingen worden in het geheugen gelezen en daarna verwijderd. Opgeslagen gegevens vragen uw toestemming en worden na een bepaalde tijd automatisch verwijderd. Als AI aanstaat, wordt uw tekst naar Google Gemini gestuurd; voer dus geen echte persoonsgegevens in.", "Esta demostración usa personas inventadas. Las imágenes subidas se leen en memoria y se descartan. Los registros guardados requieren tu consentimiento y se eliminan automáticamente pasado un tiempo. Cuando la IA está activada, tu texto se envía a Gemini de Google, así que no escribas datos personales reales."],

    /* technology */
    ["For engineers and judges. A fixed rules engine makes every decision. AI is used only to read and explain. Server features need the backend running.", "इंजीनियरों और जजों के लिए। हर निर्णय एक निश्चित नियम इंजन लेता है। AI का उपयोग केवल पढ़ने और समझाने में होता है। सर्वर सुविधाओं के लिए बैकएंड चालू होना चाहिए।", "Voor engineers en juryleden. Een vaste regelengine neemt elke beslissing. AI wordt alleen gebruikt om te lezen en uit te leggen. Serverfuncties vereisen een draaiende backend.", "Para ingenieros y jurado. Un motor de reglas fijo toma cada decisión. La IA solo se usa para leer y explicar. Las funciones de servidor necesitan el backend en marcha."],
    ["Bounded agent workflow", "सीमित एजेंट वर्कफ़्लो", "Begrensde agentworkflow", "Flujo de agente acotado"],
    ["A controller picks from a fixed set of tools: read the story, evaluate the rules, plan the next question, then write and verify an explanation. It can never grant eligibility. Every step is recorded in a trace.", "एक नियंत्रक औज़ारों के निश्चित सेट में से चुनता है: कहानी पढ़ना, नियम जाँचना, अगला प्रश्न तय करना, फिर स्पष्टीकरण लिखना और जाँचना। वह कभी पात्रता नहीं दे सकता। हर चरण ट्रेस में दर्ज होता है।", "Een controller kiest uit een vaste set tools: het verhaal lezen, de regels evalueren, de volgende vraag plannen en daarna een uitleg schrijven en verifiëren. Hij kan nooit zelf geschiktheid toekennen. Elke stap wordt in een trace vastgelegd.", "Un controlador elige entre un conjunto fijo de herramientas: leer el relato, evaluar las reglas, planificar la siguiente pregunta y luego redactar y verificar una explicación. Nunca puede conceder la elegibilidad. Cada paso queda registrado en una traza."],
    ["Experience", "अनुभव", "Ervaring", "Experiencia"],
    ["AI assistance", "AI सहायता", "AI-ondersteuning", "Asistencia de IA"],
    ["Decision core", "निर्णय का केंद्र", "Beslissingskern", "Núcleo de decisión"],
    ["Reliability", "विश्वसनीयता", "Betrouwbaarheid", "Fiabilidad"],
    ["Data", "डेटा", "Data", "Datos"],
    ["Story intake", "कहानी लेना", "Verhaal invoeren", "Recogida del relato"],
    ["Hindi, English, Dutch and Spanish UI", "हिन्दी, अंग्रेज़ी, डच और स्पेनिश इंटरफ़ेस", "Interface in Hindi, Engels, Nederlands en Spaans", "Interfaz en hindi, inglés, neerlandés y español"],
    ["Gemini fact extraction (needs key)", "Gemini से तथ्य निकालना (कुंजी चाहिए)", "Gemini-gegevensextractie (sleutel nodig)", "Extracción de datos con Gemini (requiere clave)"],
    ["Gemini document reading (needs key)", "Gemini से दस्तावेज़ पढ़ना (कुंजी चाहिए)", "Gemini-documentlezing (sleutel nodig)", "Lectura de documentos con Gemini (requiere clave)"],
    ["Verified explanations", "जाँचे हुए स्पष्टीकरण", "Geverifieerde uitleg", "Explicaciones verificadas"],
    ["Rules engine", "नियम इंजन", "Regelengine", "Motor de reglas"],
    ["Proof trace", "प्रमाण ट्रेस", "Bewijstrace", "Traza de pruebas"],
    ["Claim verifier", "दावा सत्यापक", "Claimverificatie", "Verificador de afirmaciones"],
    ["Question planner", "प्रश्न योजनाकार", "Vraagplanner", "Planificador de preguntas"],
    ["Report review queue", "रिपोर्ट समीक्षा कतार", "Wachtrij voor meldingen", "Cola de revisión de avisos"],
    ["Regression cases", "रिग्रेशन केस", "Regressiegevallen", "Casos de regresión"],
    ["CI gate workflow", "CI गेट वर्कफ़्लो", "CI-gateworkflow", "Flujo de la puerta de CI"],
    ["Twenty-six rule packs reviewed by the team", "टीम द्वारा जाँचे गए छब्बीस नियम पैक", "Zesentwintig regelpakketten, door het team beoordeeld", "Veintiséis paquetes de reglas revisados por el equipo"],
    ["Python API and SQLite", "Python API और SQLite", "Python-API en SQLite", "API de Python y SQLite"],
    ["Measured results", "मापे गए नतीजे", "Gemeten resultaten", "Resultados medidos"],
    ["From the reports in the repository. All use synthetic data and are not real-world accuracy.", "रिपॉज़िटरी की रिपोर्टों से। सभी कृत्रिम डेटा पर हैं और वास्तविक दुनिया की सटीकता नहीं हैं।", "Uit de rapporten in de repository. Alle gebruiken synthetische data en geven geen nauwkeurigheid in de praktijk weer.", "De los informes del repositorio. Todos usan datos sintéticos y no son precisión en el mundo real."],
    ["Test", "परीक्षण", "Test", "Prueba"],
    ["Result", "नतीजा", "Resultaat", "Resultado"],
    ["What it shows", "यह क्या दिखाता है", "Wat het laat zien", "Qué muestra"],
    ["Eligibility rules vs. synthetic labels", "पात्रता नियम बनाम कृत्रिम लेबल", "Geschiktheidsregels vs. synthetische labels", "Reglas de elegibilidad frente a etiquetas sintéticas"],
    ["The engine follows its encoded rules", "इंजन अपने कोड किए नियमों का पालन करता है", "De engine volgt zijn vastgelegde regels", "El motor sigue sus reglas codificadas"],
    ["Document checks vs. synthetic cases", "दस्तावेज़ जाँच बनाम कृत्रिम केस", "Documentcontroles vs. synthetische gevallen", "Comprobaciones de documentos frente a casos sintéticos"],
    ["Visible-field checks only; no OCR or authenticity claim", "केवल दिखने वाले फ़ील्ड की जाँच; कोई OCR या प्रामाणिकता का दावा नहीं", "Alleen controles van zichtbare velden; geen OCR- of echtheidsclaim", "Solo comprobaciones de campos visibles; sin OCR ni afirmación de autenticidad"],
    ["Regression gate", "रिग्रेशन गेट", "Regressiepoort", "Puerta de regresión"],
    ["Known cases keep passing", "ज्ञात केस पास होते रहते हैं", "Bekende gevallen blijven slagen", "Los casos conocidos siguen pasando"],
    ["Claim verifier, hand-written claims", "दावा सत्यापक, हाथ से लिखे दावे", "Claimverificatie, handgeschreven claims", "Verificador de afirmaciones, afirmaciones escritas a mano"],
    ["64 of 69 correct; 48 of 48 unsupported claims stopped", "69 में से 64 सही; बिना आधार के 48 में से 48 दावे रोके गए", "64 van 69 juist; 48 van 48 ongefundeerde claims gestopt", "64 de 69 correctas; 48 de 48 afirmaciones sin respaldo detenidas"],
    ["No unsupported claim wrongly passed in this set", "इस सेट में कोई बिना आधार का दावा गलती से पास नहीं हुआ", "In deze set is geen ongefundeerde claim ten onrechte doorgelaten", "En este conjunto no se aprobó por error ninguna afirmación sin respaldo"],
    ["Engine speed, one CPU, engine only", "इंजन की गति, एक CPU, केवल इंजन", "Enginesnelheid, één CPU, alleen de engine", "Velocidad del motor, una CPU, solo el motor"],
    ["2,000 rule packs checked for 200 profiles", "200 प्रोफ़ाइल के लिए 2,000 नियम पैक जाँचे गए", "2.000 regelpakketten gecontroleerd voor 200 profielen", "2.000 paquetes de reglas comprobados para 200 perfiles"],
    ["Try the three-valued rule", "तीन-मान वाला नियम आज़माइए", "Probeer de driewaardige regel", "Prueba la regla de tres valores"],
    ["Rule: household income is at most ₹4,50,000. Choose what we know.", "नियम: पारिवारिक आय अधिकतम ₹4,50,000। जो हमें पता है वह चुनिए।", "Regel: het gezinsinkomen is ten hoogste ₹4,50,000. Kies wat wij weten.", "Regla: el ingreso familiar es como máximo ₹4,50,000. Elige lo que sabemos."],
    ["Not told yet", "अभी नहीं बताया", "Nog niet opgegeven", "Aún no indicado"],
    ["TRUE. This condition is met.", "सही। यह शर्त पूरी है।", "WAAR. Aan deze voorwaarde is voldaan.", "VERDADERO. Este requisito se cumple."],
    ["Claim verifier", "दावा सत्यापक", "Claimverificatie", "Verificador de afirmaciones"],
    ["Claim to verify", "जाँचने के लिए दावा", "Te verifiëren claim", "Afirmación a verificar"],
    ["Type something an AI might say. It is checked against the scheme/yojana chosen in Find My Benefits.", "ऐसा कुछ लिखिए जो कोई AI कह सकता है। इसे \"मेरे लाभ खोजें\" में चुनी गई योजना से जाँचा जाता है।", "Typ iets wat een AI zou kunnen zeggen. Het wordt gecontroleerd aan de regeling die u in Mijn regelingen vinden koos.", "Escribe algo que podría decir una IA. Se contrasta con el programa elegido en Encontrar mis beneficios."],
    ["Run the backend regression gate and inject a controlled rule defect to prove it blocks a release.", "बैकएंड रिग्रेशन गेट चलाइए और एक नियंत्रित नियम-दोष डालिए, ताकि दिखे कि वह रिलीज़ रोक देता है।", "Draai de backend-regressiepoort en voeg een gecontroleerd regeldefect toe om te bewijzen dat een release wordt geblokkeerd.", "Ejecuta la puerta de regresión del backend e inyecta un defecto de regla controlado para comprobar que bloquea un lanzamiento."],
    ["Local demonstration of the regression gate; start the backend to run the server gate.", "रिग्रेशन गेट का स्थानीय प्रदर्शन; सर्वर गेट चलाने के लिए बैकएंड शुरू कीजिए।", "Lokale demonstratie van de regressiepoort; start de backend om de servergate te draaien.", "Demostración local de la puerta de regresión; inicia el backend para ejecutar la puerta del servidor."],
    ["Deployment gate", "डिप्लॉयमेंट गेट", "Deployment-gate", "Puerta de despliegue"],
    ["Inject defect", "दोष डालें", "Defect toevoegen", "Inyectar defecto"],
    ["Remove defect", "दोष हटाएं", "Defect verwijderen", "Quitar defecto"],
    ["Release blocked", "रिलीज़ रोकी गई", "Release geblokkeerd", "Lanzamiento bloqueado"],
    ["Release allowed", "रिलीज़ की अनुमति", "Release toegestaan", "Lanzamiento permitido"],
    ["Pass", "पास", "Geslaagd", "Aprobado"],
    ["Fail", "फेल", "Mislukt", "Fallido"],
    ["108 of 108 verified cases pass", "108 में से 108 जाँचे हुए केस पास", "108 van 108 geverifieerde gevallen slagen", "108 de 108 casos verificados aprobados"],

    /* find my benefits: people and answers */
    ["Gender (optional)", "लिंग (वैकल्पिक)", "Geslacht (optioneel)", "Género (opcional)"],
    ["Social category (optional)", "सामाजिक श्रेणी (वैकल्पिक)", "Sociale categorie (optioneel)", "Categoría social (opcional)"],
    ["Female", "महिला", "Vrouw", "Mujer"],
    ["Male", "पुरुष", "Man", "Hombre"],
    ["Other", "अन्य", "Anders", "Otro"],
    ["General", "सामान्य", "Algemeen", "General"],
    ["Class 9", "कक्षा 9", "Klas 9", "Clase 9"],
    ["Class 10", "कक्षा 10", "Klas 10", "Clase 10"],
    ["Class 11-12", "कक्षा 11-12", "Klas 11-12", "Clase 11-12"],
    ["Degree or higher (non-technical)", "डिग्री या उससे ऊपर (गैर-तकनीकी)", "Graad of hoger (niet-technisch)", "Grado o superior (no técnico)"],
    ["AICTE technical degree or diploma", "AICTE तकनीकी डिग्री या डिप्लोमा", "Technische graad of diploma (AICTE)", "Grado técnico o diploma de AICTE"],
    ["Owner", "मालिक", "Eigenaar", "Propietario"],
    ["Tenant", "किरायेदार", "Pachter", "Arrendatario"],
    ["Sharecropper", "बटाईदार", "Deelpachter", "Aparcero"],
    ["None", "कोई नहीं", "Geen", "Ninguno"],
    ["Diesel pump", "डीज़ल पंप", "Dieselpomp", "Bomba diésel"],
    ["No grid connection", "ग्रिड कनेक्शन नहीं", "Geen netaansluiting", "Sin conexión a la red"],
    ["Grid pump", "ग्रिड पंप", "Netpomp", "Bomba conectada a la red"],
    ["Entrepreneur", "उद्यमी", "Ondernemer", "Emprendedor"],
    ["Salaried", "वेतनभोगी", "In loondienst", "Asalariado"],
    ["Unemployed", "बेरोज़गार", "Werkloos", "Desempleado"],
    ["Retired", "सेवानिवृत्त", "Gepensioneerd", "Jubilado"],
    ["Yellow", "पीला", "Geel", "Amarillo"],
    ["Orange", "नारंगी", "Oranje", "Naranja"],
    ["Agriculture", "कृषि", "Landbouw", "Agricultura"],
    ["Education", "शिक्षा", "Onderwijs", "Educación"],
    ["Health", "स्वास्थ्य", "Gezondheid", "Salud"],
    ["Pension", "पेंशन", "Pensioen", "Pensión"],
    ["Business", "व्यवसाय", "Bedrijf", "Negocio"],
    ["Family Welfare", "परिवार कल्याण", "Gezinswelzijn", "Bienestar familiar"],
    ["Savings", "बचत", "Sparen", "Ahorro"],
    ["Food security", "खाद्य सुरक्षा", "Voedselzekerheid", "Seguridad alimentaria"],
    ["Insurance", "बीमा", "Verzekering", "Seguro"],
    ["Startup", "स्टार्टअप", "Startup", "Startup"],
    ["Yes", "हाँ", "Ja", "Sí"],
    ["No", "नहीं", "Nee", "No"],
    ["not given", "नहीं दिया", "niet opgegeven", "no indicado"],
    ["Choose…", "चुनिए…", "Kies…", "Elige…"],
    ["Answer", "उत्तर दें", "Beantwoorden", "Responder"],
    ["Your answer", "आपका उत्तर", "Uw antwoord", "Tu respuesta"],
    ["Too many requests. Wait a minute.", "बहुत अधिक अनुरोध। एक मिनट रुकिए।", "Te veel verzoeken. Wacht een minuut.", "Demasiadas solicitudes. Espera un minuto."],
    ["Enter an answer first.", "पहले कोई उत्तर लिखिए।", "Geef eerst een antwoord.", "Escribe primero una respuesta."],
    ["Tick the consent box first.", "पहले सहमति का बॉक्स चुनिए।", "Vink eerst het toestemmingsvakje aan.", "Marca primero la casilla de consentimiento."],
    ["Showing only the schemes/yojanas written for you", "केवल आपके लिए बनी योजनाएं दिखाई जा रही हैं", "Alleen regelingen voor u getoond", "Solo se muestran los programas pensados para ti"],

    /* why this result / what's missing */
    ["Met", "पूरी", "Voldaan", "Cumplido"],
    ["Not met", "पूरी नहीं", "Niet voldaan", "No cumplido"],
    ["Need more info", "और जानकारी चाहिए", "Meer info nodig", "Falta información"],
    ["Not applicable", "लागू नहीं", "Niet van toepassing", "No aplicable"],
    ["Eligible", "पात्र", "In aanmerking", "Elegible"],
    ["Not eligible", "पात्र नहीं", "Niet in aanmerking", "No elegible"],
    ["Explain in plain words", "सरल शब्दों में समझाएं", "Leg uit in gewone woorden", "Explicar con palabras sencillas"],
    ["Report a wrong result", "गलत नतीजे की रिपोर्ट करें", "Een fout resultaat melden", "Avisar de un resultado erróneo"],
    ["Writing and verifying…", "लिखा और जाँचा जा रहा है…", "Schrijven en verifiëren…", "Redactando y verificando…"],
    ["Tell us", "बताइए", "Vertel ons", "Cuéntanos"],
    ["Can act", "आप कर सकते हैं", "U kunt handelen", "Puedes actuar"],
    ["Add this fact so it can be checked.", "यह तथ्य जोड़िए ताकि इसे जाँचा जा सके।", "Voeg dit gegeven toe zodat het gecontroleerd kan worden.", "Añade este dato para poder comprobarlo."],
    ["If you genuinely complete this step, run the check again.", "अगर आप यह कदम सचमुच पूरा करते हैं, तो जाँच दोबारा चलाइए।", "Als u deze stap echt voltooit, voer de controle dan opnieuw uit.", "Si realmente completas este paso, vuelve a ejecutar la comprobación."],
    ["This reflects your circumstances. Correct it only if it was entered wrongly.", "यह आपकी परिस्थितियों को दर्शाता है। इसे तभी सुधारिए जब यह गलत भरा गया हो।", "Dit weerspiegelt uw situatie. Corrigeer het alleen als het verkeerd is ingevuld.", "Esto refleja tu situación. Corrígelo solo si se introdujo mal."],
    ["All conditions met. Check your documents next.", "सभी शर्तें पूरी। अब अपने दस्तावेज़ जाँचिए।", "Aan alle voorwaarden is voldaan. Controleer nu uw documenten.", "Se cumplen todos los requisitos. Revisa ahora tus documentos."],
    ["Hypothetical, not your current result", "काल्पनिक, आपका वर्तमान नतीजा नहीं", "Hypothetisch, niet uw huidige resultaat", "Hipotético, no es tu resultado actual"],
    ["Never change or misstate your circumstances to qualify.", "पात्र बनने के लिए अपनी परिस्थितियाँ कभी न बदलिए और न गलत बताइए।", "Wijzig of verdraai uw omstandigheden nooit om in aanmerking te komen.", "Nunca cambies ni falsees tu situación para cumplir los requisitos."],

    /* papers / documents */
    ["Check my papers", "मेरे कागज़ जाँचें", "Mijn papieren controleren", "Revisar mis documentos"],
    ["Or pick a sample (simulated reading)", "या कोई नमूना चुनिए (नकली पठन)", "Of kies een voorbeeld (gesimuleerde lezing)", "O elige un ejemplo (lectura simulada)"],
    ["Income certificate, valid", "आय प्रमाणपत्र, वैध", "Inkomenscertificaat, geldig", "Certificado de ingresos, válido"],
    ["Income certificate, with defects", "आय प्रमाणपत्र, कमियों के साथ", "Inkomenscertificaat, met gebreken", "Certificado de ingresos, con defectos"],
    ["Certificate with a different name", "अलग नाम वाला प्रमाणपत्र", "Certificaat met een andere naam", "Certificado con otro nombre"],
    ["Reading sample fields…", "नमूने के फ़ील्ड पढ़े जा रहे हैं…", "Voorbeeldvelden worden gelezen…", "Leyendo los campos de ejemplo…"],
    ["Confirm these fields", "इन फ़ील्ड की पुष्टि करें", "Deze velden bevestigen", "Confirmar estos campos"],
    ["Check the amber field first.", "पहले पीले फ़ील्ड को जाँचिए।", "Controleer eerst het oranje veld.", "Revisa primero el campo ámbar."],
    ["Review every extracted value before confirming.", "पुष्टि से पहले हर निकाला गया मान देखिए।", "Bekijk elke uitgelezen waarde voordat u bevestigt.", "Revisa cada valor extraído antes de confirmar."],
    ["Confirm fields first", "पहले फ़ील्ड की पुष्टि करें", "Bevestig eerst de velden", "Confirma primero los campos"],
    ["Ready on checked requirements", "जाँची गई शर्तों पर तैयार", "Klaar volgens de gecontroleerde eisen", "Listo según los requisitos comprobados"],
    ["Passed", "सफल", "Geslaagd", "Superado"],
    ["Issue", "समस्या", "Probleem", "Problema"],
    ["Found", "मिला", "Gevonden", "Encontrado"],
    ["Not found", "नहीं मिला", "Niet gevonden", "No encontrado"],
    ["Issue date not read", "जारी होने की तारीख़ पढ़ी नहीं गई", "Uitgiftedatum niet gelezen", "No se leyó la fecha de emisión"],
    ["Issued within the last 12 months", "पिछले 12 महीनों में जारी", "Uitgegeven in de laatste 12 maanden", "Emitido en los últimos 12 meses"],
    ["Issued by an accepted authority", "मान्य प्राधिकारी द्वारा जारी", "Uitgegeven door een erkende instantie", "Emitido por una autoridad aceptada"],
    ["Signature visible", "हस्ताक्षर दिख रहा है", "Handtekening zichtbaar", "Firma visible"],
    ["Office stamp visible", "कार्यालय की मुहर दिख रही है", "Kantoorstempel zichtbaar", "Sello de la oficina visible"],
    ["Name matches your profile", "नाम आपकी प्रोफ़ाइल से मेल खाता है", "Naam komt overeen met uw profiel", "El nombre coincide con tu perfil"],
    ["Income agrees with your profile", "आय आपकी प्रोफ़ाइल से मेल खाती है", "Inkomen komt overeen met uw profiel", "Los ingresos coinciden con tu perfil"],
    ["Request a fresh certificate.", "नया प्रमाणपत्र मँगवाइए।", "Vraag een nieuw certificaat aan.", "Solicita un certificado nuevo."],
    ["Obtain it from the revenue office.", "इसे राजस्व कार्यालय से प्राप्त कीजिए।", "Haal het op bij het belastingkantoor.", "Obténlo en la oficina de ingresos."],
    ["Get the certificate signed.", "प्रमाणपत्र पर हस्ताक्षर करवाइए।", "Laat het certificaat ondertekenen.", "Haz que firmen el certificado."],
    ["Get the office stamp, then rescan.", "कार्यालय की मुहर लगवाइए, फिर दोबारा स्कैन कीजिए।", "Laat het kantoor een stempel plaatsen en scan opnieuw.", "Consigue el sello de la oficina y vuelve a escanear."],
    ["Correct whichever record is wrong.", "जो रिकॉर्ड गलत है उसे सुधारिए।", "Corrigeer het gegeven dat onjuist is.", "Corrige el registro que esté mal."],
    ["Add your name on the first tab if you want this checked.", "यह जाँच चाहिए तो पहले टैब में अपना नाम जोड़िए।", "Voeg uw naam toe op het eerste tabblad als u dit gecontroleerd wilt hebben.", "Añade tu nombre en la primera pestaña si quieres que se compruebe."],
    ["Confirm which figure is correct.", "पुष्टि कीजिए कि कौन-सा आँकड़ा सही है।", "Bevestig welk bedrag juist is.", "Confirma qué cifra es la correcta."],
    ["Add your family income on the first tab to check this.", "इसे जाँचने के लिए पहले टैब में पारिवारिक आय जोड़िए।", "Voeg uw gezinsinkomen toe op het eerste tabblad om dit te controleren.", "Añade tu ingreso familiar en la primera pestaña para comprobarlo."],
    ["name", "नाम", "naam", "nombre"],
    ["income", "आय", "inkomen", "ingresos"],
    ["issued", "जारी होने की तारीख़", "uitgiftedatum", "fecha de emisión"],
    ["authority", "प्राधिकारी", "instantie", "autoridad"],
    ["signature", "हस्ताक्षर", "handtekening", "firma"],
    ["stamp", "मुहर", "stempel", "sello"],
    ["Document outside its validity period", "दस्तावेज़ अपनी वैधता अवधि से बाहर", "Document buiten de geldigheidsperiode", "Documento fuera de su periodo de validez"],
    ["Name mismatch across records", "रिकॉर्ड में नाम का मेल नहीं", "Naam komt niet overeen tussen gegevens", "El nombre no coincide entre registros"],
    ["Missing attestation", "सत्यापन गायब", "Ontbrekende bekrachtiging", "Falta la certificación"],
    ["Income condition not met", "आय की शर्त पूरी नहीं", "Inkomensvoorwaarde niet voldaan", "No se cumple el requisito de ingresos"],
    ["Bank account problem", "बैंक खाते की समस्या", "Probleem met bankrekening", "Problema con la cuenta bancaria"],
    ["The certificate was issued too long before the application date.", "प्रमाणपत्र आवेदन की तारीख़ से बहुत पहले जारी हुआ था।", "Het certificaat is te lang vóór de aanvraagdatum uitgegeven.", "El certificado se emitió demasiado tiempo antes de la fecha de solicitud."],
    ["The name on a document differs from the name on the application or bank record.", "किसी दस्तावेज़ का नाम आवेदन या बैंक रिकॉर्ड के नाम से अलग है।", "De naam op een document wijkt af van de naam op de aanvraag of in het bankgegeven.", "El nombre de un documento difiere del de la solicitud o del registro bancario."],
    ["A required signature or office stamp was not found.", "ज़रूरी हस्ताक्षर या कार्यालय की मुहर नहीं मिली।", "Een vereiste handtekening of kantoorstempel is niet gevonden.", "No se encontró una firma o un sello de la oficina obligatorios."],
    ["The recorded income is higher than the scheme ceiling.", "दर्ज आय योजना की सीमा से अधिक है।", "Het geregistreerde inkomen ligt boven de grens van de regeling.", "Los ingresos registrados superan el límite del programa."],
    ["The account details could not be used for payment.", "खाते का विवरण भुगतान के लिए उपयोग नहीं हो सका।", "De rekeninggegevens konden niet voor betaling worden gebruikt.", "No se pudieron usar los datos de la cuenta para el pago."],
    ["Request a fresh certificate from the issuing office", "जारी करने वाले कार्यालय से नया प्रमाणपत्र मँगवाइए", "Vraag een nieuw certificaat aan bij het uitgevende kantoor", "Solicita un certificado nuevo a la oficina emisora"],
    ["Re-run the readiness check before resubmitting", "दोबारा जमा करने से पहले तैयारी की जाँच फिर चलाइए", "Voer de gereedheidscontrole opnieuw uit voordat u opnieuw indient", "Vuelve a ejecutar la comprobación de preparación antes de reenviar"],
    ["Check spelling and initials on every document", "हर दस्तावेज़ में वर्तनी और आद्याक्षर जाँचिए", "Controleer spelling en initialen op elk document", "Revisa la ortografía y las iniciales en cada documento"],
    ["Ask the issuing office to correct the record that is wrong", "जो रिकॉर्ड गलत है उसे ठीक करने के लिए जारी करने वाले कार्यालय से कहिए", "Vraag het uitgevende kantoor het onjuiste gegeven te corrigeren", "Pide a la oficina emisora que corrija el registro erróneo"],
    ["Take the original back to the issuing office", "मूल दस्तावेज़ जारी करने वाले कार्यालय में वापस ले जाइए", "Breng het origineel terug naar het uitgevende kantoor", "Lleva el original de vuelta a la oficina emisora"],
    ["Upload a clear scan showing the whole page", "पूरा पन्ना दिखाने वाला साफ़ स्कैन अपलोड कीजिए", "Upload een duidelijke scan van de hele pagina", "Sube un escaneo claro de la página completa"],
    ["Confirm the figure on your certificate is correct", "पुष्टि कीजिए कि प्रमाणपत्र का आँकड़ा सही है", "Controleer of het bedrag op uw certificaat klopt", "Confirma que la cifra de tu certificado es correcta"],
    ["If it is correct, look at schemes with other conditions", "अगर वह सही है, तो दूसरी शर्तों वाली योजनाएं देखिए", "Is het correct, kijk dan naar regelingen met andere voorwaarden", "Si es correcta, mira programas con otros requisitos"],
    ["Confirm the account is active and in your own name", "पुष्टि कीजिए कि खाता चालू है और आपके अपने नाम पर है", "Controleer of de rekening actief is en op uw eigen naam staat", "Confirma que la cuenta está activa y a tu nombre"],
    ["Update the details on the application", "आवेदन में विवरण अपडेट कीजिए", "Werk de gegevens op de aanvraag bij", "Actualiza los datos de la solicitud"],
    ["Application returned: income certificate expired and office seal not visible.", "आवेदन लौटाया गया: आय प्रमाणपत्र की अवधि समाप्त और कार्यालय की मुहर दिखाई नहीं दे रही।", "Aanvraag teruggestuurd: inkomenscertificaat verlopen en kantoorstempel niet zichtbaar.", "Solicitud devuelta: certificado de ingresos caducado y sello de la oficina no visible."],
    ["Rejection remark", "अस्वीकृति की टिप्पणी", "Afwijzingsopmerking", "Observación de rechazo"],
    ["Decode remark", "टिप्पणी समझें", "Opmerking ontcijferen", "Descifrar observación"],
    ["The demo rules do not establish whether an appeal is allowed. Ask the issuing department.", "डेमो के नियम यह तय नहीं करते कि अपील की अनुमति है या नहीं। जारी करने वाले विभाग से पूछिए।", "De demoregels bepalen niet of beroep is toegestaan. Vraag het de uitgevende instantie.", "Las reglas de la demostración no establecen si se permite recurrir. Pregunta al departamento emisor."],
    ["Verify claim", "दावा जाँचें", "Claim verifiëren", "Verificar afirmación"],

    /* apply page */
    ["Your details come from Find My Benefits. This page shows only what is new.", "आपका विवरण \"मेरे लाभ खोजें\" से आता है। यह पन्ना केवल नई बातें दिखाता है।", "Uw gegevens komen uit Mijn regelingen vinden. Deze pagina toont alleen wat nieuw is.", "Tus datos vienen de Encontrar mis beneficios. Esta página solo muestra lo nuevo."],
    ["Papers checklist · Certificate check · Draft letters · What changed · Rule-change impact", "कागज़ों की सूची · प्रमाणपत्र जाँच · पत्र के मसौदे · क्या बदला · नियम बदलने का असर", "Papierenchecklist · Certificaatcontrole · Conceptbrieven · Wat is veranderd · Effect van regelwijziging", "Lista de documentos · Comprobación del certificado · Borradores de cartas · Qué cambió · Efecto de un cambio de regla"],
    ["Use made-up details only. With AI on, images and the names of missing details are sent to Google's Gemini. Results are preliminary.", "केवल काल्पनिक जानकारी का उपयोग कीजिए। AI चालू होने पर तस्वीरें और बाकी जानकारी के नाम Google के Gemini को भेजे जाते हैं। नतीजे प्रारंभिक हैं।", "Gebruik alleen verzonnen gegevens. Als AI aanstaat, worden afbeeldingen en de namen van ontbrekende gegevens naar Google Gemini gestuurd. Resultaten zijn voorlopig.", "Usa solo datos inventados. Con la IA activada, las imágenes y los nombres de los datos que faltan se envían a Gemini de Google. Los resultados son preliminares."],
    ["Start in Find My Benefits", "\"मेरे लाभ खोजें\" से शुरू कीजिए", "Begin bij Mijn regelingen vinden", "Empieza en Encontrar mis beneficios"],
    ["Enter your details and check your schemes first.", "पहले अपना विवरण भरिए और अपनी योजनाएं जाँचिए।", "Vul eerst uw gegevens in en bekijk uw regelingen.", "Primero introduce tus datos y revisa tus programas."],
    ["Go to Find My Benefits →", "\"मेरे लाभ खोजें\" पर जाएँ →", "Ga naar Mijn regelingen vinden →", "Ir a Encontrar mis beneficios →"],
    ["Agent’s next step", "एजेंट का अगला कदम", "Volgende stap van de agent", "Siguiente paso del agente"],
    ["Papers checklist", "कागज़ों की सूची", "Papierenchecklist", "Lista de documentos"],
    ["Certificate check", "प्रमाणपत्र जाँच", "Certificaatcontrole", "Comprobación del certificado"],
    ["Certificate image", "प्रमाणपत्र की तस्वीर", "Afbeelding van het certificaat", "Imagen del certificado"],
    ["Income on your certificate (₹)", "आपके प्रमाणपत्र पर आय (₹)", "Inkomen op uw certificaat (₹)", "Ingresos en tu certificado (₹)"],
    ["Cross-check", "मिलान करें", "Kruiscontrole", "Contrastar"],
    ["I agree to send a sample image to Gemini.", "मैं Gemini को एक नमूना तस्वीर भेजने के लिए सहमत हूँ।", "Ik ga akkoord met het sturen van een voorbeeldafbeelding naar Gemini.", "Acepto enviar una imagen de muestra a Gemini."],
    ["What if a rule changes?", "अगर कोई नियम बदल जाए तो?", "Wat als een regel verandert?", "¿Y si cambia una regla?"],
    ["Simulation only.", "केवल अनुकरण।", "Alleen simulatie.", "Solo simulación."],
    ["Rule", "नियम", "Regel", "Regla"],
    ["New value", "नया मान", "Nieuwe waarde", "Nuevo valor"],
    ["Show impact", "असर दिखाएं", "Effect tonen", "Mostrar el efecto"],
    ["Yes, use it", "हाँ, इसे उपयोग करें", "Ja, gebruik het", "Sí, úsalo"],
    ["Enter the income first", "पहले आय लिखिए", "Vul eerst het inkomen in", "Introduce primero los ingresos"],
    ["Tick the consent box first", "पहले सहमति का बॉक्स चुनिए", "Vink eerst het toestemmingsvakje aan", "Marca primero la casilla de consentimiento"],
    ["Choose an answer first", "पहले कोई उत्तर चुनिए", "Kies eerst een antwoord", "Elige primero una respuesta"],
    ["Type the income in.", "आय खुद लिख दीजिए।", "Typ het inkomen zelf in.", "Escribe los ingresos tú mismo."],
    ["Enter a new value", "नया मान लिखिए", "Vul een nieuwe waarde in", "Introduce un nuevo valor"],
    ["Something went wrong", "कुछ गलत हो गया", "Er is iets misgegaan", "Algo salió mal"],
    ["Checklist and letters appear once a scheme looks eligible", "जब कोई योजना पात्र दिखेगी तब सूची और पत्र दिखेंगे", "Checklist en brieven verschijnen zodra een regeling geschikt lijkt", "La lista y las cartas aparecen cuando un programa parece elegible"],
    ["Answer the question or check a certificate.", "प्रश्न का उत्तर दीजिए या कोई प्रमाणपत्र जाँचिए।", "Beantwoord de vraag of controleer een certificaat.", "Responde la pregunta o comprueba un certificado."],
    ["What changed since Find My Benefits", "\"मेरे लाभ खोजें\" के बाद क्या बदला", "Wat is veranderd sinds Mijn regelingen vinden", "Qué cambió desde Encontrar mis beneficios"],
    [": now appears eligible", ": अब पात्र दिखता है", ": lijkt nu in aanmerking te komen", ": ahora parece elegible"],
    [": now needs information", ": अब और जानकारी चाहिए", ": heeft nu meer informatie nodig", ": ahora necesita más información"],
    ["Same", "वही", "Hetzelfde", "Igual"],
    ["Changes", "बदलता है", "Verandert", "Cambia"],
    ["rule policy", "नियम नीति", "regelbeleid", "política de reglas"],

    /* states (Hindi only; Dutch and Spanish keep the official names) */
    ["Maharashtra", "महाराष्ट्र", "Maharashtra", "Maharashtra"],
    ["Karnataka", "कर्नाटक", "Karnataka", "Karnataka"], ["Tamil Nadu", "तमिलनाडु", "Tamil Nadu", "Tamil Nadu"], ["Delhi", "दिल्ली", "Delhi", "Delhi"],
    ["Andhra Pradesh", "आंध्र प्रदेश", "Andhra Pradesh", "Andhra Pradesh"], ["Arunachal Pradesh", "अरुणाचल प्रदेश", "Arunachal Pradesh", "Arunachal Pradesh"], ["Assam", "असम", "Assam", "Assam"],
    ["Bihar", "बिहार", "Bihar", "Bihar"], ["Chhattisgarh", "छत्तीसगढ़", "Chhattisgarh", "Chhattisgarh"], ["Goa", "गोवा", "Goa", "Goa"], ["Gujarat", "गुजरात", "Gujarat", "Gujarat"],
    ["Haryana", "हरियाणा", "Haryana", "Haryana"], ["Himachal Pradesh", "हिमाचल प्रदेश", "Himachal Pradesh", "Himachal Pradesh"], ["Jharkhand", "झारखंड", "Jharkhand", "Jharkhand"],
    ["Kerala", "केरल", "Kerala", "Kerala"], ["Madhya Pradesh", "मध्य प्रदेश", "Madhya Pradesh", "Madhya Pradesh"], ["Manipur", "मणिपुर", "Manipur", "Manipur"],
    ["Meghalaya", "मेघालय", "Meghalaya", "Meghalaya"], ["Mizoram", "मिज़ोरम", "Mizoram", "Mizoram"], ["Nagaland", "नागालैंड", "Nagaland", "Nagaland"], ["Odisha", "ओडिशा", "Odisha", "Odisha"],
    ["Punjab", "पंजाब", "Punjab", "Punjab"], ["Rajasthan", "राजस्थान", "Rajasthan", "Rajasthan"], ["Sikkim", "सिक्किम", "Sikkim", "Sikkim"], ["Telangana", "तेलंगाना", "Telangana", "Telangana"],
    ["Tripura", "त्रिपुरा", "Tripura", "Tripura"], ["Uttar Pradesh", "उत्तर प्रदेश", "Uttar Pradesh", "Uttar Pradesh"], ["Uttarakhand", "उत्तराखंड", "Uttarakhand", "Uttarakhand"],
    ["West Bengal", "पश्चिम बंगाल", "West-Bengalen", "Bengala Occidental"], ["Jammu and Kashmir", "जम्मू और कश्मीर", "Jammu en Kasjmir", "Jammu y Cachemira"], ["Ladakh", "लद्दाख", "Ladakh", "Ladakh"],
    ["Puducherry", "पुदुच्चेरी", "Puducherry", "Puducherry"], ["Chandigarh", "चंडीगढ़", "Chandigarh", "Chandigarh"]
  ];

  ROWS.forEach(function (r) {
    if (!(r[0] in L.hi)) L.hi[r[0]] = r[1];
    if (!(r[0] in L.nl)) L.nl[r[0]] = r[2];
    if (!(r[0] in L.es)) L.es[r[0]] = r[3];
  });

  /* Strings that sat in the dictionaries in the wrong register or language are replaced here. */
  Object.assign(L.es, {
    "Your name (optional)": "Tu nombre (opcional)",
    "Only used to compare with a document. Leave it blank if you prefer.": "Solo se usa para compararlo con un documento. Déjalo en blanco si lo prefieres.",
    "Tip: add your name on the first tab to test the name check.": "Consejo: añade tu nombre en la primera pestaña para probar la verificación del nombre."
  });
  var RD = "General readiness checks, not scheme-specific rules. Visible fields only; documents are not authenticated.";
  L.hi[RD] = L.hi[RD] || "सामान्य तैयारी जाँच, योजना-विशेष नियम नहीं। केवल दिखने वाले फ़ील्ड; दस्तावेज़ों की प्रामाणिकता की पुष्टि नहीं की जाती।";
  L.nl[RD] = "Algemene gereedheidscontroles, geen regelingsspecifieke regels. Alleen zichtbare velden; documenten worden niet geauthenticeerd.";
  L.es[RD] = L.es[RD] || "Comprobaciones generales de preparación, no reglas específicas de cada programa. Solo campos visibles; los documentos no se autentican.";

  /* ---- lookup ---- */
  var norm = function (s) { return String(s).replace(/\s+/g, " ").trim(); };
  var cache = {}, cacheSize = {};
  function table(lang) {
    var t = L[lang] || {}, n = Object.keys(t).length;
    if (!cache[lang] || cacheSize[lang] !== n) {
      var m = {};
      Object.keys(t).forEach(function (k) { m[norm(k)] = t[k]; });
      cache[lang] = m; cacheSize[lang] = n;
    }
    return cache[lang];
  }
  function direct(lang, s) { var v = table(lang)[norm(s)]; return v === undefined ? null : v; }

  var PL = { hi: 0, nl: 1, es: 2 };
  function pick(lang, a) { return a[PL[lang]]; }
  function T(lang, s) { var r = translate(lang, s); return r; }
  var SRC = function (lang, v) {
    var m;
    if (v === "self-declared") return pick(lang, ["स्वयं घोषित", "zelf opgegeven", "declarado por ti"]);
    if ((m = /^stated: (.*)$/.exec(v))) return pick(lang, ["आपने बताया: ", "door u vermeld: ", "indicado por ti: "]) + T(lang, m[1]);
    if ((m = /^inferred from (.*)$/.exec(v))) return pick(lang, [T(lang, m[1]) + " से अनुमानित", "afgeleid uit " + T(lang, m[1]), "deducido de " + T(lang, m[1])]);
    return v;
  };
  var PATTERNS = [
    [/^(\d+) eligible, (\d+) need more info$/, function (l, m) { return pick(l, [m[1] + " पात्र, " + m[2] + " को और जानकारी चाहिए", m[1] + " in aanmerking, " + m[2] + " hebben meer informatie nodig", m[1] + (m[1] === "1" ? " elegible, " : " elegibles, ") + m[2] + " necesitan más información"]); }],
    [/^(\d+) of (\d+) conditions? met$/, function (l, m) { return pick(l, [m[2] + " में से " + m[1] + " शर्तें पूरी", m[1] + " van " + m[2] + " voorwaarden voldaan", m[1] + " de " + m[2] + " requisitos cumplidos"]); }],
    [/^Showing only the schemes\/yojanas written for you: (\d+)$/, function (l, m) { return T(l, "Showing only the schemes/yojanas written for you") + ": " + m[1]; }],
    [/^Rule version (.+) · preliminary result$/, function (l, m) { return pick(l, ["नियम संस्करण " + m[1] + " · प्रारंभिक नतीजा", "Regelversie " + m[1] + " · voorlopig resultaat", "Versión de la regla " + m[1] + " · resultado preliminar"]); }],
    [/^Applies in (.+)\. Transcribed from the official source on (.+)\. (Reviewed by the team|Awaiting human review: treat as preliminary)\.$/, function (l, m) {
      var rev = m[3] === "Reviewed by the team" ? pick(l, ["टीम द्वारा जाँचा गया।", "Beoordeeld door het team.", "Revisado por el equipo."]) : pick(l, ["मानव समीक्षा बाकी: इसे प्रारंभिक मानिए।", "Wacht op beoordeling door een mens: beschouw als voorlopig.", "Pendiente de revisión humana: trátalo como preliminar."]);
      return pick(l, ["लागू: " + T(l, m[1]) + "। आधिकारिक स्रोत से " + m[2] + " को लिया गया। " + rev, "Geldt in " + T(l, m[1]) + ". Overgenomen uit de officiële bron op " + m[2] + ". " + rev, "Se aplica en " + T(l, m[1]) + ". Transcrito de la fuente oficial el " + m[2] + ". " + rev]);
    }],
    [/^(.*) · your fact: (.*) \((self-declared|stated: .*|inferred from .*)\)$/, function (l, m) { return m[1] + " · " + pick(l, ["आपका तथ्य: ", "uw gegeven: ", "tu dato: "]) + T(l, m[2]) + " (" + SRC(l, m[3]) + ")"; }],
    [/^(.+) · (\d+)% confidence$/, function (l, m) { return T(l, m[1]) + " · " + m[2] + pick(l, ["% विश्वास", "% zekerheid", "% de confianza"]); }],
    [/^Needs attention: (\d+) issues?$/, function (l, m) { return pick(l, ["ध्यान चाहिए: " + m[1] + " समस्या", "Aandacht nodig: " + m[1] + (m[1] === "1" ? " probleem" : " problemen"), "Requiere atención: " + m[1] + (m[1] === "1" ? " problema" : " problemas")]); }],
    [/^Issued (\d+) days ago$/, function (l, m) { return pick(l, [m[1] + " दिन पहले जारी", m[1] + " dagen geleden uitgegeven", "Emitido hace " + m[1] + " días"]); }],
    [/^Document: (.+)\. Profile: (.+)$/, function (l, m) { var p = m[2] === "name not given" ? pick(l, ["नाम नहीं दिया", "naam niet opgegeven", "nombre no indicado"]) : m[2] === "family income not given" ? pick(l, ["पारिवारिक आय नहीं दी", "gezinsinkomen niet opgegeven", "ingreso familiar no indicado"]) : m[2];
      var d = m[1] === "not read" ? pick(l, ["पढ़ा नहीं गया", "niet gelezen", "no leído"]) : m[1];
      return pick(l, ["दस्तावेज़: " + d + "। प्रोफ़ाइल: " + p, "Document: " + d + ". Profiel: " + p, "Documento: " + d + ". Perfil: " + p]); }],
    [/^Document: (₹.+)$/, function (l, m) { return pick(l, ["दस्तावेज़: ", "Document: ", "Documento: "]) + m[1]; }],
    [/^Draft letter: (.+)$/, function (l, m) { return pick(l, ["पत्र का मसौदा: ", "Conceptbrief: ", "Borrador de carta: "]) + m[1]; }],
    [/^For: (.+)$/, function (l, m) { return pick(l, ["इनके लिए: ", "Voor: ", "Para: "]) + m[1]; }],
    [/^Confirm: (.+)$/, function (l, m) { return pick(l, ["पुष्टि कीजिए: ", "Bevestig: ", "Confirma: "]) + T(l, m[1]); }],
    [/^Mismatch: (.+)$/, function (l, m) { return pick(l, ["बेमेल: ", "Verschil: ", "Discrepancia: "]) + T(l, m[1]); }],
    [/^Your certificate says (.+)\. You have not given this yet\.$/, function (l, m) { return pick(l, ["आपके प्रमाणपत्र में " + m[1] + " लिखा है। आपने यह अभी तक नहीं बताया है।", "Uw certificaat vermeldt " + m[1] + ". U hebt dit nog niet opgegeven.", "Tu certificado indica " + m[1] + ". Aún no lo has indicado."]); }],
    [/^Answer this question: it blocks (\d+) scheme\(s\)\.$/, function (l, m) { return pick(l, ["इस प्रश्न का उत्तर दीजिए: यह " + m[1] + " योजना को रोक रहा है।", "Beantwoord deze vraag: ze blokkeert " + m[1] + " regeling(en).", "Responde esta pregunta: bloquea " + m[1] + " programa(s)."]); }],
    [/^Chosen by (.+)\. Eligibility is decided only by the rules engine\.$/, function (l, m) { return pick(l, ["चुनने वाला: " + T(l, m[1]) + "। पात्रता केवल नियम इंजन तय करता है।", "Gekozen door " + T(l, m[1]) + ". Geschiktheid wordt alleen door de regelengine bepaald.", "Elegido por " + T(l, m[1]) + ". La elegibilidad solo la decide el motor de reglas."]); }],
    [/^I said (.+)$/, function (l, m) { return pick(l, ["मैंने कहा " + m[1], "Ik zei " + m[1], "Yo dije " + m[1]]); }],
    [/^Certificate says (.+)$/, function (l, m) { return pick(l, ["प्रमाणपत्र में " + m[1] + " है", "Certificaat vermeldt " + m[1], "El certificado indica " + m[1]]); }],
    [/^Assumed requirements: (.*)\.$/, function (l, m) { return pick(l, ["मानी गई शर्तें: ", "Aangenomen voorwaarden: ", "Requisitos supuestos: "]) + m[1] + "."; }],
    [/^Likely cause: (.+)$/, function (l, m) { return pick(l, ["संभावित कारण: ", "Waarschijnlijke oorzaak: ", "Causa probable: "]) + T(l, m[1]); }],
    [/^(\d)\. (.+)$/, function (l, m) { return m[1] + ". " + T(l, m[2]); }],
    [/^(RG-\S+) · expected (.+) · got (.+)$/, function (l, m) { return m[1] + " · " + pick(l, ["अपेक्षित ", "verwacht ", "esperado "]) + T(l, m[2]) + pick(l, [" · मिला ", " · kreeg ", " · obtenido "]) + T(l, m[3]); }],
    [/^Step (\d+)$/, function (l, m) { return pick(l, ["चरण ", "Stap ", "Paso "]) + m[1]; }],
    [/^The proof trace agrees: (\d+) of (\d+) conditions are met\.$/, function (l, m) { return pick(l, ["प्रमाण ट्रेस सहमत है: " + m[2] + " में से " + m[1] + " शर्तें पूरी हैं।", "De bewijstrace komt overeen: aan " + m[1] + " van " + m[2] + " voorwaarden is voldaan.", "La traza de pruebas coincide: se cumplen " + m[1] + " de " + m[2] + " requisitos."]); }],
    [/^The engine's outcome is (Eligible|Not eligible)\.$/, function (l, m) { return pick(l, ["इंजन का नतीजा है: ", "De uitkomst van de engine is: ", "El resultado del motor es: "]) + T(l, m[1]) + "."; }],
    [/^Report (.+) saved for human review$/, function (l, m) { return pick(l, ["रिपोर्ट " + m[1] + " मानव समीक्षा के लिए सहेजी गई", "Melding " + m[1] + " opgeslagen voor beoordeling door een mens", "Aviso " + m[1] + " guardado para revisión humana"]); }]
  ];

  function translate(lang, s) {
    if (lang === "en" || !L[lang] || s == null) return s;
    s = String(s);
    var d = direct(lang, s);
    if (d !== null) return d;
    var n = norm(s);
    for (var i = 0; i < PATTERNS.length; i++) {
      var m = PATTERNS[i][0].exec(n);
      if (m) { var out = PATTERNS[i][1](lang, m); if (out) return out; }
    }
    if (n.indexOf(" · ") > 0) {
      var parts = n.split(" · "), changed = false;
      var tp = parts.map(function (p) { var t = translate(lang, p); if (t !== p) changed = true; return t; });
      if (changed) return tp.join(" · ");
    }
    return s;
  }

  /* Translate every text node and common attributes under root. The English source of each node is remembered,
     so switching between any two languages always starts from English and never double-translates. */
  function localize(root, lang) {
    root = root || document;
    var walker = document.createTreeWalker(root.nodeType === 9 ? root.body : root, NodeFilter.SHOW_TEXT), n;
    while ((n = walker.nextNode())) {
      var p = n.parentElement;
      if (p && /^(SCRIPT|STYLE|NOSCRIPT)$/.test(p.tagName)) continue;
      var cur = n.nodeValue;
      if (n._enlSet !== undefined && cur === n._enlSet) { /* untouched since we wrote it */ }
      else { n._enl = cur; }
      var src = n._enl;
      if (!src.trim()) continue;
      var t = lang === "en" ? src : translate(lang, src.trim());
      var next = t === src.trim() ? src : src.replace(src.trim(), function () { return t; });
      n._enlSet = next;
      if (cur !== next) n.nodeValue = next;
    }
    var attrs = ["placeholder", "aria-label", "title", "alt"];
    (root.querySelectorAll ? root : document).querySelectorAll("[placeholder],[aria-label],[title],[alt]").forEach(function (el) {
      attrs.forEach(function (a) {
        if (!el.hasAttribute(a)) return;
        var key = "enl" + a.replace("-", ""), setKey = key + "Set", cur = el.getAttribute(a);
        if (el.dataset[setKey] !== undefined && el.dataset[setKey] === cur) { /* ours */ }
        else el.dataset[key] = cur;
        var out = lang === "en" ? el.dataset[key] : translate(lang, el.dataset[key]);
        el.dataset[setKey] = out;
        if (cur !== out) el.setAttribute(a, out);
      });
    });
    if (document.title) {
      if (!document._enlTitleSet || document._enlTitleSet !== document.title) document._enlTitle = document.title;
      var tt = lang === "en" ? document._enlTitle : translate(lang, document._enlTitle);
      document._enlTitleSet = tt; document.title = tt;
    }
  }

  window.enlTranslate = translate;
  window.enlLocalize = localize;
})();
