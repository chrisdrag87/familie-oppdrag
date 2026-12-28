"""Varene på handlelista: mengde, hvilken avdeling de står i, og et lite bilde. Ren Python, uten Home Assistant."""
from __future__ import annotations

import math
import re
from functools import lru_cache

SECTIONS: dict[str, tuple[str, str]] = {
    "frukt": ("Frukt og grønt", "🥦"), "brod": ("Brød og bakst", "🍞"), "kjott": ("Kjøtt og fisk", "🥩"), "kjol": ("Meieri og egg", "🥛"),
    "torr": ("Tørrvarer", "🥫"), "frys": ("Frys", "❄️"), "drikke": ("Drikke", "🥤"), "snacks": ("Snacks og godt", "🍫"),
    "hus": ("Hus og rengjøring", "🧽"), "pleie": ("Apotek og pleie", "🧴"), "barn": ("Barn og dyr", "🐾"), "annet": ("Annet", "🛒"),
}

# avdeling -> «vare bilde, vare bilde». Uten bilde brukes avdelingens.
_WORDS = {
    "frukt": "eple 🍎, pære 🍐, banan 🍌, appelsin 🍊, klementin 🍊, mandarin 🍊, sitron 🍋, lime 🍋, drue 🍇, jordbær 🍓, blåbær 🍇, bringebær 🍓, melon 🍉, vannmelon 🍉, ananas 🍍, mango 🥭, kiwi 🥝, "
             "fersken 🍑, nektarin 🍑, plomme 🍑, avokado 🥑, tomat 🍅, agurk 🥒, salat 🥬, isbergsalat 🥬, ruccola 🥬, spinat 🥬, paprika 🌶️, chili 🌶️, løk, rødløk, purre, vårløk 🌿, hvitløk, ingefær, "
             "gulrot 🥕, gulrøtter 🥕, potet 🥔, søtpotet 🍠, brokkoli 🥦, blomkål 🥦, kål 🥬, rødkål 🥬, squash 🥒, aubergine 🍆, sopp 🍄, sjampinjong 🍄, mais 🌽, kålrot, sellerirot, sukkerert, reddik, "
             "basilikum 🌿, persille 🌿, koriander 🌿, gressløk 🌿, dill 🌿, timian 🌿, mynte 🌿, frukt 🍎, grønnsak 🥕, grønnsaker 🥕, bær 🍓, grønnkål 🥬, fennikel 🌿, asparges 🌿, stangselleri 🥬, pastinakk 🥕, rødbete, sjalottløk, pak choi 🥬, bønnespirer 🌿, sitrongress 🌿, granateple 🍎, rosmarin 🌿, salvie 🌿, ramsløk 🌿, aspargesbønner 🌿",
    "brod": "brød 🍞, loff 🍞, kneipp 🍞, rundstykke 🥖, baguette 🥖, bagett 🥖, bolle 🥐, bagel 🥯, croissant 🥐, lompe, lefse, tacolefse 🌮, tortilla 🌮, pitabrød, hamburgerbrød 🍔, pølsebrød 🌭, pizzabunn 🍕, "
            "polarbrød 🍞, knekkebrød 🍞, focaccia 🍞, ciabatta 🍞, flatbrød, kake 🍰, wienerbrød 🥐, naan",
    "kjott": "kjøttdeig 🥩, karbonadedeig 🥩, kjøtt 🥩, biff 🥩, entrecote 🥩, koteletter 🍖, kotelett 🍖, ribbe 🍖, pinnekjøtt 🍖, kylling 🍗, kyllingfilet 🍗, kyllinglår 🍗, kalkun 🍗, filet 🥩, bacon 🥓, skinke 🥓, "
             "pølse 🌭, pølser 🌭, grillpølse 🌭, wienerpølse 🌭, salami 🍖, servelat 🍖, spekeskinke 🥓, kjøttkake 🍖, kjøttbolle 🍖, hamburger 🍔, burger 🍔, laks 🐟, ørret 🐟, torsk 🐟, sei 🐟, fisk 🐟, fiskekake 🐟, "
             "fiskebolle 🐟, fiskegrateng 🐟, fiskepudding 🐟, reker 🍤, reke 🍤, scampi 🍤, røkelaks 🐟, leverpostei, pålegg 🥓, lam 🍖, svin 🍖, indrefilet 🥩, chorizo 🌭, parmaskinke 🥓, spekeskinke 🥓, høyrygg 🥩, reinskav 🥩, elg 🥩, and 🍗, kveite 🐟, hyse 🐟, blåskjell 🦪, falukorv 🌭, kjøtt av svin 🍖",
    "kjol": "melk 🥛, lettmelk 🥛, helmelk 🥛, skummetmelk 🥛, havremelk 🥛, kulturmelk 🥛, fløte 🥛, kremfløte 🥛, matfløte 🥛, rømme 🥛, crème fraîche 🥛, creme fraiche 🥛, yoghurt 🥛, skyr 🥛, kesam 🥛, "
            "cottage cheese 🧀, smør, margarin, ost 🧀, gulost 🧀, norvegia 🧀, jarlsberg 🧀, brunost 🧀, hvitost 🧀, revet ost 🧀, parmesan 🧀, mozzarella 🧀, feta 🧀, fetaost 🧀, kremost 🧀, philadelphia 🧀, egg 🥚, "
            "gjær, juice 🍊, appelsinjuice 🍊, eplejuice 🍎, smoothie 🍓, hummus, tzatziki, vaniljesaus 🥛, sjokolademelk 🥛, ricotta 🧀, mascarpone 🧀, halloumi 🧀, geitost 🧀, kefir 🥛, eggeplomme 🥚, eggehvite 🥚, burrata 🧀",
    "torr": "ris 🍚, basmatiris 🍚, jasminris 🍚, sushiris 🍚, risengrynsris 🍚, grøtris 🍚, pasta 🍝, spagetti 🍝, spaghetti 🍝, makaroni 🍝, lasagneplater 🍝, lasagneplate 🍝, nudler 🍜, mel 🌾, hvetemel 🌾, havregryn 🌾, sukker 🍚, melis 🍚, bakepulver, natron, "
            "vaniljesukker, salt 🧂, pepper 🧂, krydder 🧂, tacokrydder 🌮, kanel, kardemomme, olje, olivenolje, rapsolje, eddik, soyasaus 🍶, saus, brun saus, bearnaise, tomatsaus 🍅, pastasaus 🍝, tacosaus 🌮, salsa 🌮, "
            "ketchup 🍅, sennep, majones, dressing, hakkede tomater 🥫, tomatpuré 🥫, tomatpure 🥫, tomatsuppe 🥣, suppe 🥣, buljong 🥣, bønner 🥫, kikerter 🥫, linser 🥫, ertestuing 🥫, tunfisk 🥫, makrell i tomat 🥫, "
            "kokosmelk 🥥, syltetøy 🍓, honning 🍯, nugatti 🍫, peanøttsmør 🥜, prim, kaviar, frokostblanding 🥣, cornflakes 🥣, müsli 🥣, taco 🌮, tacoskjell 🌮, kaffe ☕, te 🍵, kakao ☕, rosiner 🍇, nøtter 🥜, mandler 🥜, "
            "sukrin, kokesjokolade 🍫, gelé, pannekakerøre 🥞, vaffelrøre 🥞, potetmos 🥔, tyttebærsyltetøy 🍓, arborioris 🍚, risottoris 🍚, bulgur 🌾, couscous 🌾, quinoa 🌾, byggryn 🌾, polenta 🌽, maisenna 🌽, maizena 🌽, potetmel 🥔, strøkavring 🍞, griljermel 🍞, brødsmuler 🍞, panko 🍞, "
            "tagliatelle 🍝, penne 🍝, fusilli 🍝, linguine 🍝, tortellini 🍝, gnocchi 🍝, pesto 🌿, ajvar 🌶️, kapers 🫒, oliven 🫒, sriracha 🌶️, sambal oelek 🌶️, fiskesaus 🍶, østerssaus 🍶, hoisinsaus 🍶, worcestershiresaus 🍶, sesamolje 🫒, kokosolje 🥥, balsamico 🍶, tahini, "
            "kokoskrem 🥥, karripasta 🌶️, currypaste 🌶️, chilisaus 🌶️, oregano 🧂, karri 🧂, spisskummen 🧂, gurkemeie 🧂, muskat 🧂, muskatnøtt 🧂, nellik 🧂, kajennepepper 🧂, cayennepepper 🧂, safran 🧂, garam masala 🧂, laurbærblad 🌿, estragon 🧂, "
            "stjerneanis 🧂, vaniljestang 🧂, sesamfrø 🌾, chiafrø 🌾, linfrø 🌾, solsikkekjerner 🌾, gresskarkjerner 🌾, valnøtter 🥜, cashewnøtter 🥜, pinjekjerner 🥜, sirup 🍯, lønnesirup 🥞, gelatin, artisjokkhjerter 🥫, mandelflak 🥜",
    "frys": "is 🍦, vaniljeis 🍦, sjokoladeis 🍦, fløteis 🍦, saftis 🍦, iskrem 🍦, pinneis 🍦, frossenpizza 🍕, pizza 🍕, grandiosa 🍕, fiskepinner 🐟, fiskepinne 🐟, pommes frites 🍟, frosne bær 🍓, frosne grønnsaker 🥦, wok 🥦, nuggets 🍗, erter, isbiter ❄️, frossen",
    "drikke": "brus 🥤, 7up 🥤, cola 🥤, pepsi 🥤, solo 🥤, fanta 🥤, sprite 🥤, farris 💧, mineralvann 💧, vann 💧, saft 🥤, øl 🍺, vin 🍷, cider 🍺, energidrikk 🥤, iste 🍵, drikke 🥤, tonic 🥤",
    "snacks": "potetgull 🥔, chips 🥔, sjokolade 🍫, melkesjokolade 🍫, godteri 🍬, smågodt 🍬, seigmenn 🍬, lakris 🍬, tyggis 🍬, popkorn 🍿, popcorn 🍿, kjeks 🍪, peanøtter 🥜, dip, ostepop 🍿, kvikk lunsj 🍫, julegodt 🍬, lørdagsgodt 🍬",
    "hus": "dopapir 🧻, toalettpapir 🧻, tørkepapir 🧻, tørkerull 🧻, kjøkkenrull 🧻, servietter 🧻, oppvaskmiddel 🧽, oppvasktabletter 🧽, oppvasktablett 🧽, zalo 🧽, svamp 🧽, klut 🧽, vaskemiddel 🧺, tøyvask 🧺, tøymykner 🧺, "
           "klorin 🧴, søppelpose 🗑️, søppelposer 🗑️, bosspose 🗑️, plastfolie, aluminiumsfolie, bakepapir, matpapir, fryseposer, brødposer, lyspære 💡, lyspærer 💡, batteri 🔋, batterier 🔋, stearinlys 🕯️, telys 🕯️, fyrstikker 🔥, "
           "grillkull 🔥, tennbriketter 🔥, blomster 💐",
    "pleie": "såpe 🧼, håndsåpe 🧼, dusjsåpe 🧴, sjampo 🧴, shampoo 🧴, balsam 🧴, tannkrem 🦷, tannbørste 🦷, tanntråd 🦷, deodorant 🧴, bind, tampong, q-tips, bomullspads, plaster 💊, paracet 💊, paracetamol 💊, ibux 💊, vitamin 💊, "
             "tran 💊, solkrem 🧴, barberhøvel, barberskum 🧴, krem 🧴, nesespray 💊, leppepomade 💄",
    "barn": "bleier 👶, bleie 👶, våtservietter 👶, våtserviett 👶, babygrøt 👶, barnemat 👶, grøt 🥣, smokk 👶, morsmelkerstatning 🍼, kattemat 🐱, kattesand 🐱, hundemat 🐶, hundepose 🐶, fuglemat 🐦, kaninfôr 🐰, dyremat 🐾",
}
_ENGLISH = {
    "frukt": "apple 🍎, apples 🍎, pear 🍐, banana 🍌, orange 🍊, clementine 🍊, mandarin 🍊, lemon 🍋, lime 🍋, grapes 🍇, strawberries 🍓, blueberries 🍇, raspberries 🍓, watermelon 🍉, pineapple 🍍, mango 🥭, kiwi 🥝, peach 🍑, "
             "plum 🍑, avocado 🥑, tomato 🍅, tomatoes 🍅, cucumber 🥒, lettuce 🥬, salad 🥬, spinach 🥬, bell pepper 🌶️, peppers 🌶️, onion, red onion, garlic, ginger, carrot 🥕, carrots 🥕, potato 🥔, potatoes 🥔, sweet potato 🍠, "
             "broccoli 🥦, cauliflower 🥦, cabbage 🥬, kale 🥬, courgette 🥒, zucchini 🥒, aubergine 🍆, eggplant 🍆, mushrooms 🍄, mushroom 🍄, sweetcorn 🌽, corn 🌽, celery 🥬, radish, basil 🌿, parsley 🌿, coriander 🌿, cilantro 🌿, "
             "mint 🌿, fruit 🍎, vegetables 🥕, berries 🍓, asparagus 🌿, fennel 🌿, leek 🌿, leeks 🌿, spring onions 🌿, shallots, beetroot, rosemary 🌿, thyme 🌿, dill 🌿, chives 🌿, chilli 🌶️",
    "brod": "bread 🍞, toast 🍞, rolls 🥖, bread rolls 🥖, buns 🥐, burger buns 🍔, hot dog buns 🌭, bagels 🥯, croissants 🥐, tortillas 🌮, wraps 🌮, pitta bread, pita bread, naan bread, pizza base 🍕, crispbread 🍞, cake 🍰, muffins 🥐, crumpets 🥐",
    "kjott": "mince 🥩, beef mince 🥩, ground beef 🥩, minced meat 🥩, beef 🥩, steak 🥩, pork 🍖, pork chops 🍖, lamb 🍖, chicken 🍗, chicken breast 🍗, chicken thighs 🍗, turkey 🍗, bacon 🥓, ham 🥓, sausages 🌭, sausage 🌭, hot dogs 🌭, "
             "meatballs 🍖, burgers 🍔, meat 🥩, salami 🍖, salmon 🐟, cod 🐟, trout 🐟, fish 🐟, fishcakes 🐟, prawns 🍤, shrimp 🍤, smoked salmon 🐟",
    "kjol": "milk 🥛, oat milk 🥛, soy milk 🥛, almond milk 🥛, cream 🥛, sour cream 🥛, yoghurt 🥛, yogurt 🥛, cottage cheese 🧀, butter, margarine, cheese 🧀, grated cheese 🧀, cheddar 🧀, cream cheese 🧀, parmesan 🧀, mozzarella 🧀, "
            "feta 🧀, eggs 🥚, orange juice 🍊, apple juice 🍎, juice 🍊, hummus, chocolate milk 🥛",
    "torr": "rice 🍚, pasta 🍝, spaghetti 🍝, macaroni 🍝, lasagne sheets 🍝, noodles 🍜, flour 🌾, oats 🌾, porridge oats 🌾, sugar 🍚, icing sugar 🍚, baking powder, yeast, vanilla, salt 🧂, black pepper 🧂, spices 🧂, taco seasoning 🌮, cinnamon, "
            "oil, olive oil, vinegar, soy sauce 🍶, sauce, pasta sauce 🍝, tomato sauce 🍅, salsa 🌮, ketchup 🍅, mustard, mayonnaise, mayo, dressing, chopped tomatoes 🥫, tomato paste 🥫, tomato puree 🥫, soup 🥣, stock cubes 🥣, beans 🥫, "
            "baked beans 🥫, chickpeas 🥫, lentils 🥫, tuna 🥫, coconut milk 🥥, jam 🍓, honey 🍯, peanut butter 🥜, chocolate spread 🍫, cereal 🥣, cornflakes 🥣, muesli 🥣, granola 🥣, taco shells 🌮, coffee ☕, tea 🍵, cocoa ☕, raisins 🍇, "
            "nuts 🥜, almonds 🥜, maple syrup 🥞, arborio rice 🍚, bulgur 🌾, couscous 🌾, quinoa 🌾, cornflour 🌽, cornstarch 🌽, breadcrumbs 🍞, pesto 🌿, capers 🫒, olives 🫒, fish sauce 🍶, oyster sauce 🍶, sesame oil 🫒, curry powder 🧂, "
            "oregano 🧂, cumin 🧂, turmeric 🧂, paprika 🧂, nutmeg 🧂, cayenne pepper 🧂, bay leaves 🌿, sesame seeds 🌾, walnuts 🥜, curry paste 🌶️",
    "frys": "ice cream 🍦, ice lollies 🍦, popsicles 🍦, frozen pizza 🍕, pizza 🍕, fish fingers 🐟, fish sticks 🐟, french fries 🍟, oven chips 🍟, frozen berries 🍓, frozen vegetables 🥦, chicken nuggets 🍗, peas, frozen peas, ice cubes ❄️, frozen",
    "drikke": "lemonade 🥤, soda 🥤, soft drinks 🥤, water 💧, sparkling water 💧, squash drink 🥤, beer 🍺, wine 🍷, iced tea 🍵, drinks 🥤",
    "snacks": "crisps 🥔, potato chips 🥔, chocolate 🍫, sweets 🍬, candy 🍬, chewing gum 🍬, popcorn 🍿, biscuits 🍪, cookies 🍪, crackers 🍪, peanuts 🥜",
    "hus": "toilet paper 🧻, toilet roll 🧻, kitchen roll 🧻, paper towels 🧻, napkins 🧻, tissues 🧻, washing-up liquid 🧽, dish soap 🧽, dishwasher tablets 🧽, sponges 🧽, cloths 🧽, laundry detergent 🧺, washing powder 🧺, fabric softener 🧺, "
           "bleach 🧴, bin bags 🗑️, trash bags 🗑️, cling film, tin foil, baking paper, freezer bags, light bulbs 💡, batteries 🔋, candles 🕯️, matches 🔥, charcoal 🔥, flowers 💐",
    "pleie": "soap 🧼, hand soap 🧼, shower gel 🧴, conditioner 🧴, toothpaste 🦷, toothbrush 🦷, floss 🦷, pads, tampons, cotton buds, plasters 💊, band-aids 💊, painkillers 💊, ibuprofen 💊, vitamins 💊, sunscreen 🧴, razors, shaving foam 🧴, "
             "lip balm 💄, moisturiser 🧴",
    "barn": "nappies 👶, diapers 👶, baby wipes 👶, wet wipes 👶, baby food 👶, formula 🍼, cat food 🐱, cat litter 🐱, dog food 🐶, dog treats 🐶, bird seed 🐦, pet food 🐾",
}

_DANISH = {
    "frukt": "æble 🍎, æbler 🍎, pære 🍐, banan 🍌, appelsin 🍊, clementin 🍊, mandarin 🍊, citron 🍋, citroner 🍋, lime 🍋, vindruer 🍇, jordbær 🍓, blåbær 🍇, hindbær 🍓, melon 🍉, vandmelon 🍉, ananas 🍍, mango 🥭, kiwi 🥝, fersken 🍑, "
             "nektarin 🍑, blomme 🍑, blommer 🍑, avocado 🥑, tomat 🍅, tomater 🍅, agurk 🥒, salat 🥬, icebergsalat 🥬, rucola 🥬, spinat 🥬, peberfrugt 🌶️, chili 🌶️, løg, rødløg, porre, porrer, forårsløg 🌿, hvidløg, ingefær, gulerod 🥕, "
             "gulerødder 🥕, kartoffel 🥔, kartofler 🥔, sød kartoffel 🍠, søde kartofler 🍠, broccoli 🥦, blomkål 🥦, kål 🥬, hvidkål 🥬, rødkål 🥬, grønkål 🥬, squash 🥒, aubergine 🍆, svampe 🍄, champignon 🍄, champignoner 🍄, majs 🌽, "
             "selleri 🥬, knoldselleri, radise, radiser, rødbede, rødbeder, basilikum 🌿, persille 🌿, koriander 🌿, purløg 🌿, dild 🌿, timian 🌿, mynte 🌿, frugt 🍎, grøntsager 🥕, bær 🍓",
    "brod": "brød 🍞, rugbrød 🍞, franskbrød 🍞, toastbrød 🍞, boller 🥐, rundstykker 🥖, flute 🥖, flutes 🥖, croissant 🥐, tortillas 🌮, wraps 🌮, pitabrød, burgerboller 🍔, pølsebrød 🌭, hotdogbrød 🌭, pizzabund 🍕, pizzadej 🍕, "
            "knækbrød 🍞, kage 🍰, wienerbrød 🥐, naanbrød",
    "kjott": "hakket oksekød 🥩, hakket kød 🥩, hakket grisekød 🥩, oksekød 🥩, kød 🥩, bøf 🥩, bøffer 🥩, flæskesteg 🍖, svinekød 🍖, grisekød 🍖, koteletter 🍖, medister 🌭, medisterpølse 🌭, mørbrad 🥩, frikadeller 🍖, kødboller 🍖, "
             "kylling 🍗, kyllingefilet 🍗, kyllingebryst 🍗, kyllingelår 🍗, kalkun 🍗, bacon 🥓, skinke 🥓, pølser 🌭, hotdogpølser 🌭, spegepølse 🍖, salami 🍖, rullepølse 🍖, leverpostej, pålæg 🥓, burger 🍔, laks 🐟, røget laks 🐟, torsk 🐟, "
             "rødspætte 🐟, sild 🐟, fisk 🐟, fiskefrikadeller 🐟, rejer 🍤, lam 🍖",
    "kjol": "mælk 🥛, letmælk 🥛, minimælk 🥛, skummetmælk 🥛, sødmælk 🥛, kærnemælk 🥛, havremælk 🥛, kakaomælk 🥛, fløde 🥛, piskefløde 🥛, madlavningsfløde 🥛, creme fraiche 🥛, cremefraiche 🥛, yoghurt 🥛, skyr 🥛, koldskål 🥛, "
            "hytteost 🧀, smør, kærgården, margarine, ost 🧀, skiveost 🧀, revet ost 🧀, danbo 🧀, havarti 🧀, parmesan 🧀, mozzarella 🧀, feta 🧀, flødeost 🧀, æg 🥚, gær, juice 🍊, appelsinjuice 🍊, æblejuice 🍎, hummus",
    "torr": "ris 🍚, jasminris 🍚, grødris 🍚, pasta 🍝, spaghetti 🍝, makaroni 🍝, lasagneplader 🍝, nudler 🍜, mel 🌾, hvedemel 🌾, havregryn 🌾, sukker 🍚, flormelis 🍚, bagepulver, natron, vaniljesukker, salt 🧂, peber 🧂, krydderi 🧂, "
            "krydderier 🧂, tacokrydderi 🌮, kanel, kardemomme, olie, olivenolie, rapsolie, eddike, sojasauce 🍶, sovs, brun sovs, bearnaisesovs, tomatsovs 🍅, pastasovs 🍝, salsa 🌮, ketchup 🍅, sennep, mayonnaise, remoulade, dressing, "
            "flåede tomater 🥫, hakkede tomater 🥫, tomatpuré 🥫, tomatpure 🥫, tomatsuppe 🥣, suppe 🥣, bouillon 🥣, bønner 🥫, kikærter 🥫, linser 🥫, tun 🥫, makrel i tomat 🥫, kokosmælk 🥥, syltetøj 🍓, honning 🍯, nutella 🍫, "
            "pålægschokolade 🍫, jordnøddesmør 🥜, morgenmad 🥣, cornflakes 🥣, müsli 🥣, tacoskaller 🌮, kaffe ☕, te 🍵, kakao ☕, rosiner 🍇, nødder 🥜, mandler 🥜, ristede løg, syltede agurker 🥒",
    "frys": "is 🍦, vaniljeis 🍦, ispinde 🍦, frossen pizza 🍕, pizza 🍕, fiskepinde 🐟, pomfritter 🍟, pommes frites 🍟, frosne bær 🍓, frosne grøntsager 🥦, ærter, isterninger ❄️, frossen, frosne",
    "drikke": "sodavand 🥤, cola 🥤, danskvand 💧, vand 💧, saft 🥤, saftevand 🥤, øl 🍺, vin 🍷, rødvin 🍷, hvidvin 🍷, energidrik 🥤, iste 🍵, drikkevarer 🥤",
    "snacks": "chips 🥔, chokolade 🍫, mælkechokolade 🍫, slik 🍬, bland selv slik 🍬, fredagsslik 🍬, vingummi 🍬, lakrids 🍬, tyggegummi 🍬, popcorn 🍿, kiks 🍪, småkager 🍪, jordnødder 🥜, dip",
    "hus": "toiletpapir 🧻, køkkenrulle 🧻, servietter 🧻, opvaskemiddel 🧽, opvasketabs 🧽, svampe til opvask 🧽, karklude 🧽, vaskemiddel 🧺, vaskepulver 🧺, skyllemiddel 🧺, klorin 🧴, affaldsposer 🗑️, skraldeposer 🗑️, husholdningsfilm, "
           "sølvpapir, stanniol, bagepapir, fryseposer, madpapir, lyspære 💡, pærer til lampen 💡, batterier 🔋, stearinlys 🕯️, fyrfadslys 🕯️, tændstikker 🔥, grillkul 🔥, blomster 💐",
    "pleie": "sæbe 🧼, håndsæbe 🧼, shampoo 🧴, balsam 🧴, tandpasta 🦷, tandbørste 🦷, tandtråd 🦷, deodorant 🧴, bind, tamponer, vatpinde, plaster 💊, panodil 💊, pamol 💊, ipren 💊, vitaminer 💊, solcreme 🧴, barberskum 🧴, creme 🧴, læbepomade 💄",
    "barn": "bleer 👶, ble 👶, vådservietter 👶, babymad 👶, grød 🥣, sut 👶, modermælkserstatning 🍼, kattemad 🐱, kattegrus 🐱, hundemad 🐶, hundeposer 🐶, fuglefoder 🐦, dyrefoder 🐾",
}


def _read(words: dict[str, str]) -> dict[str, tuple[str, str]]:
    out: dict[str, tuple[str, str]] = {}
    for section, line in words.items():
        for word in line.split(","):
            name, _, icon = word.strip().rpartition(" ")
            out.update({name: (section, icon)} if name and not re.search(r"\w", icon) else {word.strip(): (section, SECTIONS[section][1])})
    return out


NORSK = _read(_WORDS)
ENGLISH = _read(_ENGLISH)
DANISH = _read(_DANISH)
LISTS = {"nb": NORSK, "da": DANISH}  # andre språk får den engelske
KNOWN = {**ENGLISH, **DANISH, **NORSK}  # alle kjennes igjen, uansett hvilket språk familien bruker

UNITS = r"potter?|kg|hg|g|l|dl|cl|ml|stk|pk|pakke|pakker|pose|poser|boks|bokser|flaske|flasker|glass|bunt|kartong|kartonger|brett|ds|dåser?|flasker?|glas|bundt|bakker?|karton|kartoner|ruller?|bøtter?|packs?|bags?|cans?|tins?|bottles?|box|boxes|jars?|lbs?|oz|pcs|bunch|loaf|loaves|cartons?"
_FRONT = re.compile(rf"^(\d+(?:[.,]\d+)?)\s*(?:x\s+)?(?:({UNITS})\b\.?)?\s+(.+)$", re.IGNORECASE)
_BACK = re.compile(rf"^(.+?)\s+(?:x\s*)?\(?(\d+(?:[.,]\d+)?)\s*({UNITS})?\)?$", re.IGNORECASE)
_ENDINGS = ("", "s", "es", "er", "r", "e", "en", "et", "a", "ene", "ne")


def split(text: str) -> list[str]:
    """«melk, brød og egg» er tre varer. «Salt og pepper» er én, og «1,5 l melk» også."""
    parts = [p.strip() for p in re.split(r"(?<!\d),|,(?!\d)|[;\n]", text) if p.strip()]
    if len(parts) > 1 and (m := re.search(r" (?:og|and) ", parts[-1])):
        parts[-1:] = [parts[-1][: m.start()].strip(), parts[-1][m.end() :].strip()]
    return [p for p in parts if p]


def parse(text: str) -> tuple[str, str]:
    """«2 l melk» gir («Melk», «2 l»). Uten mengde er den tom."""
    text = re.sub(r"\s+", " ", text).strip()[:80]
    if m := _FRONT.match(text):
        amount, unit, name = m.groups()
        name = re.sub(r"^of ", "", name)  # «2 cans of tomatoes»
    elif (m := _BACK.match(text)) and re.search(r"[^\W\d]", m.group(1)):
        name, amount, unit = m.groups()
    else:
        name, amount, unit = text, "", None
    name = name.strip()
    return name[:1].upper() + name[1:], (amount.replace(".", ",") + (f" {unit.lower()}" if unit else "")).strip()


def text(name: str, amount: str) -> str:
    """Slik varen står på lista i Home Assistant."""
    return f"{amount} {name[:1].lower() + name[1:]}" if amount else name


def key(name: str) -> str:
    return name.casefold().strip()


def whole(amount: str) -> str:
    """Ingen kan kjøpe en kvart potte eller en halv agurk. Vekt og volum får stå."""
    m = re.fullmatch(r"(\d+,\d+)(?: (.+))?", amount)
    if not m or (m[2] or "") in ("kg", "hg", "g", "l", "dl", "cl", "ml", "lb", "lbs", "oz"):
        return amount
    return f"{math.ceil(float(m[1].replace(',', '.')) - .02)}{' ' + m[2] if m[2] else ''}"


def add_amount(a: str, b: str) -> str:
    """Slå sammen to mengder. Ingen mengde teller som én, men bare når den andre er et antall."""
    if not a and not b:
        return ""
    ma, mb = (re.fullmatch(r"(\d+(?:,\d+)?)(?: (\w+))?", x or "1") for x in (a, b))
    if ma and mb and ma.group(2) == mb.group(2):
        n = float(ma.group(1).replace(",", ".")) + float(mb.group(1).replace(",", "."))
        return f"{n:g}".replace(".", ",") + (f" {ma.group(2)}" if ma.group(2) else "")
    return a if not b else b if not a else a if a == b else f"{a} + {b}"[:30]


# Det samme grønne kan stå i flere hyller. Hermetisk, tørket, malt og kokt til kraft er tørrvarer, og frossent ligger i frysen
_PREPARED = tuple((re.compile(rx), where) for rx, where in (
    (r"\b(hermeti\w*|hakke(de|te) tomat\w*|flådde? tomat\w*|flåede tomat\w*|canned|tinned|chopped tomatoes|(på|i) (boks|dåse))\b", ("torr", "🥫")),
    (r"(kraft|buljong|bouillon|fond)(terning\w*|pulver)?$|\b(stock|broth)( cubes?)?$", ("torr", "🥣")),
    (r"\b(fros(sen|set|ne|te)|frozen|dybfros(sen|ne))\b", ("frys", "❄️")),
    (r"\b(soltørk\w*|sun.?dried)\b", ("torr", "🍅")),
    (r"flak$|flakes$|\b(tørk(et|ede)|tørr(et|ede)|dried|malt|kvernet|stødt|støtt)\b|(løks?|chili|paprika|ingefær|løg|garlic|onion|ginger)[ -]?(pulver|powder)$", ("torr", "🧂"))))


def _prepared(name: str) -> tuple[str, str] | None:
    if re.search(r"havreflak|kornflak|\bcorn ?flakes", name):
        return ("torr", "🥣")
    return next((where for rx, where in _PREPARED if rx.search(name)), None)


_FORMS = [(word, tuple(word + end for end in _ENDINGS), where) for word, where in KNOWN.items()]


@lru_cache(maxsize=2000)
def place(name: str) -> tuple[str, str]:
    """Avdeling og bilde. Norske ord settes sammen, så «lettmelk» er melk, og «melkesjokolade» er sjokolade: slutten bestemmer."""
    n = key(name)
    if n in KNOWN:
        return KNOWN[n]
    best, rank = _prepared(n) or ("annet", SECTIONS["annet"][1]), (0, 0)
    if best[0] != "annet":
        return best
    spaced = f" {n} "
    for word, forms, where in _FORMS:
        if any(n == w or n.endswith(" " + w) or (len(word) > 3 and n.endswith(w)) for w in forms):
            now = (3, len(word))
        elif len(word) > 2 and any(f" {w} " in spaced for w in forms):
            now = (2, len(word))
        elif len(word) > 4 and n.startswith(word):
            now = (1, len(word))
        else:
            continue
        if now > rank:
            best, rank = where, now
    return best
