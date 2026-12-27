"""Palavras que o filtro de apelidos recusa (CONTEXTO_CODIGO.md, 7.9).

AVISO: este arquivo contém palavrões e ofensas, porque é a lista do filtro.

Português, inglês e espanhol. Como acrescentar uma palavra: escreva-a no grupo
certo, separada por espaço. Não precisa repetir com acento, maiúscula, número
no lugar de letra ("c4ralho"), letra de som igual ("karalho", "phoda") nem
letra repetida ("puuuta"): o filtro (`filtro_apelido.py`) já cobre. Depois,
rode os testes: eles conferem que nomes comuns continuam passando.
"""

# Recusadas em qualquer lugar de uma palavra: "caralh" pega "caralho" e
# "caralhudo". Só entram trechos longos que não aparecem em nomes nem em
# palavras comuns ("puta" não serve: está em "disputa" e "deputado").
TRECHOS = """
    caralh cralho buceta bucetinh buceton bucetud bucetao boceta xoxota piroca pirocud
    pirocao pirocona piroquinh arrombad punheta punheteir siririqueir viadinh viadao
    traveco putaria filhodaputa filhadaputa filhodumaputa filhadumaputa putaquepariu
    putaqueopariu tomarnocu tomanocu fodase estupr pedofil nazista retardad pornogra
    masturba kuklux

    fuck faggot asshole bullshit cocksuck dickhead blowjob handjob pedophil paedophil
    pornhub xvideos

    hijodeputa hijaputa hijoputa gilipolla pendej chingatumadre
""".split()

# Recusadas só quando são a palavra inteira: "cu" não pode barrar "Cunha".
# Expressões vão sem espaço ("macacopreto" pega "macaco preto").
PALAVRAS = """
    pica picas pika pikas pikao pikona pikudo pikuda pikinha cu cus meucu seucu nocu
    noku paunocu vaisefoder cusao cuzao cuzoes cuzinho cusinho cuzudo cusudo cuzuda
    cusuda siririca hitler heilhitler puta putas puto putos putinha putinhas putinho
    putona putao puteiro porra merda merdas merdinha merdinhas bosta bostas bostinha
    cacete foda fodas sefode mefode foder fodeu fodo fodido fodida fodedor fuder fudeu
    fudido fudida sefuder sefude xota buseta busetinha xereca boquete boqueteiro
    boqueteira cona viado viados viada bicha bichas bichona bixa bixas bixona sapatao
    sapatona baitola boiola corno cornos corna vadia vadias vagabunda vagabundas
    rapariga penis vagina clitoris porno mongoloide meurabo meupau meupinto meupiru toba
    tobas meutoba seutoba brioco fiofo furico macacopreto macacapreta pretofedido
    pretafedida negrofedido negrafedida chupameupau chupapau chuparola chupapica
    xupameupau xupapau xuparola xupapica nazi nazis pauduro paugrande paugrosso roladura
    rolagrossa rolagrande tesao tesudo tesuda gozar gozei gozando esporrar suruba
    xavasca pepeca pepequinha sexo cagada cagao cagona caraio caralio crlh krlh crl krl
    kct bct ppk fdp vsf vsfd vsff vtnc vtmnc tnc tmnc pnc pqp

    nigger niggers nigga niggas shit shits shitty shithead cunt cunts bitch bitches
    whore whores slut sluts pussy twat wank wanker motherfucker fag fags tranny retard
    retards retarded chink chinks spic spics gook gooks wetback rapist porn dildo tits
    boobs fck cumshot

    coño putita putito mierda mierdas mierdita joder jodido jodida culo culero cabron
    cabrona cabrones maricon maricones chingada chingado chingar follar sudaca negrata
    zorraputa hdp joputa culiao culiado mamahuevo mamaguevo chupapollas comepollas
""".split()

# Recusadas quando são o apelido inteiro, porque têm outro sentido comum
# acompanhadas: "Rola Bola", "Ana L", "Cavalo Crioulo". Acompanhadas, só se
# tiverem número no lugar de letra ("Ana r0la").
SOZINHAS = """
    rola rolas crioulo crioula anal ku cock cum fuk verga polla
""".split()

# Passam escritas normalmente ("João Pinto", "Dick"), mas quem troca letra por
# número ("p1nto", "d1ck") está disfarçando a palavra, e aí são recusadas.
SO_COM_NUMERO = """
    pinto pintao pintudo pau picao picona picudo picuda rolao rolinha xana xaninha veado
    dick
""".split()
