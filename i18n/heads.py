S = '<span class="serif">'
E = '</span>'
def h(*p): return ''.join(p)

# (RU inner html, EN inner html, UZ inner html)
HEADS = [
 ("FeedCore — завод "+S+"полного цикла"+E+" переработки",
  "FeedCore — a "+S+"full-cycle"+E+" processing plant",
  "FeedCore — "+S+"to‘liq siklli"+E+" qayta ishlash zavodi"),

 ("Линия, которая "+S+"не зависит"+E+" от погоды и сезона",
  "A line that "+S+"does not depend"+E+" on weather or season",
  "Ob-havoga va mavsumga "+S+"bog‘liq bo‘lmagan"+E+" liniya"),

 ("Во что мы "+S+"верим"+E,
  "What we "+S+"believe in"+E,
  "Biz nimaga "+S+"ishonamiz"+E),

 ("Как менялся "+S+"завод"+E,
  "How the plant "+S+"changed"+E,
  "Zavod qanday "+S+"o‘zgardi"+E),

 ("Свяжитесь "+S+"с нами"+E,
  "Get in "+S+"touch"+E,
  "Biz bilan "+S+"bog‘laning"+E),

 ("Производственная "+S+"площадка"+E,
  "The production "+S+"site"+E,
  "Ishlab chiqarish "+S+"maydonchasi"+E),

 ("Мясокостная "+S+"мука"+E,
  "Meat and bone "+S+"meal"+E,
  "Go‘sht-suyak "+S+"uni"+E),

 ("Замкнутый цикл "+S+"от сырья"+E+" до кормового белка",
  "A closed loop "+S+"from raw material"+E+" to feed protein",
  S+"Xomashyodan"+E+" yem oqsiligacha yopiq sikl"),

 ("Что такое "+S+"мясокостная"+E+" мука",
  "What "+S+"meat and bone meal"+E+" is",
  "Go‘sht-suyak uni "+S+"nima"+E+" degani"),

 ("Кормовые ингредиенты "+S+"собственного"+E+" производства",
  "Feed ingredients of "+S+"our own"+E+" production",
  S+"O‘zimiz"+E+" ishlab chiqargan yem ingredientlari"),

 ("Партия "+S+"не уходит"+E+" без протокола",
  "No batch "+S+"leaves"+E+" without a report",
  "Partiya "+S+"protokolsiz"+E+" chiqmaydi"),

 ("Пять шагов "+S+"от заявки"+E+" до отгрузки",
  "Five steps "+S+"from request"+E+" to shipment",
  S+"Arizadan"+E+" jo‘natishgacha besh qadam"),

 ("Рендеринг "+S+"и обращение"+E+" с биологическими отходами",
  "Rendering "+S+"and handling"+E+" of biological waste",
  "Rendering "+S+"va biologik"+E+" chiqindilar bilan ishlash"),

 ("Запросить "+S+"прайс-лист"+E,
  "Request a "+S+"price list"+E,
  S+"Narxlar ro‘yxatini"+E+" so‘rash"),

 ("Мясокостная мука "+S+"и кормовые"+E+" ингредиенты",
  "Meat and bone meal "+S+"and feed"+E+" ingredients",
  "Go‘sht-suyak uni "+S+"va yem"+E+" ingredientlari"),

 ("Линия, на которой "+S+"рождается"+E+" мука",
  "The line where "+S+"the meal"+E+" is born",
  S+"Un tug‘iladigan"+E+" liniya"),

 ("Кому и зачем "+S+"нужна"+E+" мясокостная мука",
  "Who needs "+S+"meat and bone meal"+E+" and why",
  "Go‘sht-suyak uni kimga va nega "+S+"kerak"+E),

 ("Куриная мясокостная "+S+"мука"+E,
  "Chicken meat and bone "+S+"meal"+E,
  "Tovuq go‘sht-suyak "+S+"uni"+E),

 ("Рыбная "+S+"мука"+E,
  "Fish "+S+"meal"+E,
  "Baliq "+S+"uni"+E),

 ("Расширяем "+S+"линейку"+E,
  "Expanding the "+S+"range"+E,
  S+"Assortimentni"+E+" kengaytiramiz"),

 ("Чем продукты "+S+"отличаются"+E,
  "How the products "+S+"differ"+E,
  "Mahsulotlar nimasi bilan "+S+"farq qiladi"+E),

 ("Как продукт "+S+"приезжает"+E+" к вам",
  "How the product "+S+"reaches"+E+" you",
  "Mahsulot sizga "+S+"qanday keladi"+E),

 ("Частые вопросы "+S+"о продукции"+E,
  "Frequently asked questions "+S+"about the products"+E,
  "Mahsulot bo‘yicha "+S+"ko‘p beriladigan savollar"+E),

 ("Рендеринг "+S+"и переработка"+E+" биологических отходов",
  "Rendering "+S+"and processing"+E+" of biological waste",
  "Biologik chiqindilarni "+S+"rendering va qayta ishlash"+E),

 ("Что мы "+S+"берём"+E+" на себя",
  "What we "+S+"take on"+E,
  "Nimani "+S+"o‘z zimmamizga"+E+" olamiz"),

 ("Приезжаем "+S+"своей"+E+" техникой",
  "We come with "+S+"our own"+E+" equipment",
  S+"O‘z texnikamiz"+E+" bilan kelamiz"),

 ("Что мы "+S+"принимаем"+E,
  "What we "+S+"accept"+E,
  "Nimani "+S+"qabul qilamiz"+E),

 ("От звонка "+S+"до акта"+E,
  "From the call "+S+"to the certificate"+E,
  "Qo‘ng‘iroqdan "+S+"dalolatnomagacha"+E),

 ("Кому это "+S+"нужно"+E,
  "Who this "+S+"is for"+E,
  "Bu "+S+"kimga kerak"+E),

 ("Частые вопросы "+S+"по услугам"+E,
  "Frequently asked questions "+S+"about the services"+E,
  "Xizmatlar bo‘yicha "+S+"ko‘p beriladigan savollar"+E),

 ("Как выбрать <span class=\"serif\">мясокостную</span> муку",
  "How to choose <span class=\"serif\">meat and bone</span> meal",
  "<span class=\"serif\">Go‘sht-suyak</span> unini qanday tanlash"),

 ("Что запросить у <span class=\"serif\">поставщика</span>",
  "What to ask the <span class=\"serif\">supplier</span> for",
  "<span class=\"serif\">Yetkazib beruvchidan</span> nimani so‘rash kerak"),

 ("Частые вопросы о <span class=\"serif\">выборе</span> муки",
  "FAQ on <span class=\"serif\">choosing</span> the meal",
  "Unni <span class=\"serif\">tanlash</span> bo‘yicha ko‘p beriladigan savollar"),

 ("Утилизация отходов <span class=\"serif\">птицефабрики</span>",
  "Poultry farm <span class=\"serif\">waste</span> disposal",
  "Parranda fabrikasi <span class=\"serif\">chiqindilarini</span> utilizatsiya qilish"),

 ("Что подготовить к <span class=\"serif\">заявке</span>",
  "What to prepare for the <span class=\"serif\">request</span>",
  "<span class=\"serif\">Arizaga</span> nimani tayyorlash kerak"),

 ("Частые вопросы <span class=\"serif\">птицефабрик</span>",
  "FAQ from <span class=\"serif\">poultry farms</span>",
  "<span class=\"serif\">Parranda fabrikalarining</span> ko‘p beriladigan savollari"),

 ("Рыбная мука: как <span class=\"serif\">выбрать</span> и купить",
  "Fish meal: how to <span class=\"serif\">choose</span> and buy",
  "Baliq uni: qanday <span class=\"serif\">tanlash</span> va sotib olish"),

 ("Частые вопросы о <span class=\"serif\">рыбной</span> муке",
  "FAQ on <span class=\"serif\">fish</span> meal",
  "<span class=\"serif\">Baliq</span> uni bo‘yicha ko‘p beriladigan savollar"),

 ("Утилизация отходов <span class=\"serif\">мясокомбината</span>",
  "Meat plant <span class=\"serif\">waste</span> disposal",
  "Go‘sht kombinati <span class=\"serif\">chiqindilarini</span> utilizatsiya qilish"),

 ("Частые вопросы <span class=\"serif\">мясокомбинатов</span>",
  "FAQ from <span class=\"serif\">meat plants</span>",
  "<span class=\"serif\">Go‘sht kombinatlarining</span> ko‘p beriladigan savollari"),
]
