"""Palavras que o filtro de apelidos recusa (CONTEXTO_CODIGO.md, 7.9).

AVISO: este arquivo contém palavrões e ofensas, porque é a lista do filtro.

Português, inglês e espanhol. Como acrescentar uma palavra: escreva-a no grupo
certo, separada por espaço. Não precisa repetir com acento, maiúscula, número
no lugar de letra ("c4ralho") nem letra repetida ("puuuta"): o filtro
(`filtro_apelido.py`) já cobre. Depois, rode os testes: eles conferem que nomes
comuns continuam passando.
"""

# Recusadas em qualquer lugar de uma palavra: "caralh" pega "caralho" e
# "caralhudo". Só entram trechos longos que não aparecem em nomes nem em
# palavras comuns ("puta" não serve: está em "disputa" e "deputado").
TRECHOS = """
    caralh karalh buceta bucetinh buceton boceta xoxota piroca pirocud arrombad punheta
    punheteir siririqueir viadinh viadao traveco putaria filhodaputa filhadaputa
    fodase estuprad estupro pedofil nazista retardad pornogra

    fuck faggot asshole bullshit cocksuck dickhead blowjob
    handjob pedophil paedophil

    hijodeputa hijaputa hijoputa gilipolla pendej chingatumadre
""".split()

# Recusadas só quando são a palavra inteira: "cu" não pode barrar "Cunha".
# Expressões vão sem espaço ("macacopreto" pega "macaco preto").
PALAVRAS = """
    cu cus meucu seucu nocu paunocu tomarnocu vaitomarnocu vaisefoder cusao cuzao cuzoes cuzinho cuzudo cuzuda siririca hitler heilhitler puta putas puto putos putinha putinhas putinho putona putao
    porra merda merdas merdinha merdinhas bosta bostas bostinha cacete foda fodas sefode
    mefode foder fodeu fodo fodido fodida fodedor fuder fudeu fudido fudida xota
    xereca boquete boqueteiro boqueteira cona viado viados viada bicha bichas
    bichona sapatao sapatona baitola boiola corno cornos corna vadia vadias
    vagabunda vagabundas rapariga penis vagina clitoris porno mongoloide
    meurabo meupau meupinto meupiru toba tobas meutoba seutoba brioco fiofo furico
    macacopreto macacapreta pretofedido pretafedida negrofedido negrafedida
    chupameupau chupapau chuparola chupapica fdp vsf vtnc vtmnc pqp nazi nazis

    nigger niggers nigga niggas shit shits shitty shithead cunt cunts bitch bitches whore whores slut sluts
    pussy twat wank wanker motherfucker fag fags tranny retard retards retarded chink
    chinks spic spics gook gooks wetback rapist porn dildo tits boobs

    coño putita putito mierda mierdas mierdita joder jodido jodida culo culero cabron cabrona cabrones
    maricon maricones chingada chingado chingar follar sudaca negrata zorraputa hdp
""".split()

# Recusadas só quando são o apelido inteiro, porque têm outro sentido comum
# acompanhadas: "Pica-Pau", "Rola Bola", "Ana L", "Cavalo Crioulo".
SOZINHAS = """
    pica picas rola rolas crioulo crioula anal
    cock cum
    verga polla
""".split()
