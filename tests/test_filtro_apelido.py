"""Filtro de palavrões do apelido (CONTEXTO_CODIGO.md, 7.9)."""

import pytest

from src.models.regras.filtro_apelido import e_ofensivo
from src.models.regras.palavras_bloqueadas import PALAVRAS, SOZINHAS, TRECHOS

PERMITIDOS = """
Ana|André|Paula|João Pinto|Veado|Cunha|Jesus Cunha|Cunhado|DaCunha|Marcus Vinicius|Culinária|Curitiba
Lucas|LuCas|Cuca|Cuiabá|Jacuí|Aranha|Amador|Mama|Saco|Pau Brasil|Burro|Idiota|Cerveja|Computador
Deputado|Disputa|Reputação|Caputa|Rolando|Rola Bola|Picasso|Pica-Pau|Assis|Cassandra|Analu|Analice
Ana L|Ana L.|Macaco|Negra Li|Preta Gil|Dick|Van Dyke|Essex|Nice|Furão|Cassete|Xana|Torneira|Heroína
Tucano|Onça|Sem Sorte|Homer Dallas|Oscar Alho|Hancock|Peacock|Scunthorpe|Yamashita|Matsushita|Niger
Nigéria|Kike|Paki|Concha|Muñoz|Cono Sur|Año Nuevo|Mariconda|Fuchs|Esmeralda|kkk|kkkkk|Bia 455|2026
Ana 123|J. P. Silva|Ana C. Lima|Maria-Clara|Анна|李小龙|Xuxa|Alex|Max|Félix|Putin|Vera|Porto|Fagundes
Titas|Bichara|Cornélio|Merd|Viadutos|Vagner|Cuba|Cumbuca|Conan|Shirley|Horácio|Cavalo Crioulo
Belisario Porras|Maricá|Fodé|Schittler|Pacuzinho|Puñet
Wan K.|Shi T.|Chin K|Con A|Fa G.|C. U. Lima|Luis C. U.|A. B.|Tobias|Cristobal
Meury|Meurer Silva|Ana Meunier|Bartolomeu Dias|Romeu Silva|Meu|Minha|Minhas|Meu 10|Caminha Souza|Miñana|Miñarro|Minhaj|Minhazul Islam|Minhanh|Seu Jorge
""".replace("\n", "|").strip("|").split("|")

BLOQUEADOS = """
puta|Puta|PUTA|PuTa|puta123|put4|put4123|p.u.t.a|p u t a|p_u-t.a|pu ta|puuuta|xxputaxx|Ana Puta|AnaPuta
caralho|karalho|c4ralho|caralhudo|car alho|porra|p0rra|merda|m3rda|bosta|b0st4|buceta|BUCETA|xoxota
foda-se|fodase|f0d4|foder|cu|Cú|cuu|C.U|Ana Cu|cuzão|cuzao|arrombado|viado|v14d0|viadinho|bicha|sapatão
traveco|piroca|pica|Pica|rola|punheta|filho da puta|filhodaputa|fdp|F.D.P|vsf|vtnc|pqp|corno|vagabunda
nazista|hitler|crioulo|macaco preto|retardado|estupro|estuprador|pedófilo
fuck|FUCK|f.u.c.k|fuuuck|fucker|xXfuckXx|shit|sh1t|5hit|bitch|b1tch|nigger|n1gg3r|nigga|faggot|cunt|slut
whore|asshole|motherfucker|pussy|cock|nazi
coño|mierda|m1erda|joder|hijo de puta|hijoputa|gilipollas|pendejo|maricón|cabrón|culo|polla|sudaca
рutа|bucetinha|bucetona|cusão|putinho|putita|merdinhas|retarded|meucu|vaisefoder|Vai Tomar no Cu
Meu rabo|minha pica|MINHA PICA|m3u rabo|meu.rabo|MeuRabo|meurabo|minhapica|meus ovos|Minhas Bolas
meu amor|Minha Sorte|Ana meu bem|meeeu rabo
m e u ovo|M.E.U amor|m-i-n-h-a vara|miNha pica|MiNhA vara|meu 10 rabo|meu_2_ovos
Toba|Meu toba|T0ba|meutoba|brioco|fiofó
p.i.c.a|p i c a|c.o.c.k|a n a l|f uck|Ana F.D.P|c u
""".replace("\n", "|").strip("|").split("|")


@pytest.mark.parametrize("apelido", PERMITIDOS)
def test_nome_comum_passa(apelido):
    assert not e_ofensivo(apelido)


@pytest.mark.parametrize("apelido", BLOQUEADOS)
def test_palavrao_e_disfarce_sao_recusados(apelido):
    assert e_ofensivo(apelido)


def test_toda_palavra_da_lista_e_recusada():
    # Pega erro de digitação ao acrescentar palavras (acento, maiúscula, sinal).
    assert [p for p in TRECHOS + PALAVRAS + SOZINHAS if not e_ofensivo(p)] == []
