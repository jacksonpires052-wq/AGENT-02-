# Diário do time

Cada agente escreve aqui 1 linha por rodada: data, nome, o que achou, ramo com a proposta, fonte.

- 31/12/2026: time criado. Mapa na v40 (dia e noite, viadutos, Zafira ligado à avenida).
- 31/12/2026: Nando entrou no time. Velocidade no notebook do Jackson na v40: viaduto da Raposo 40 quadros por segundo de dia; Centro 26 de dia e 20 de noite, com o brilho de cinema desligado sozinho. Fresta vista na emenda do chão com a rampa da Raposo.
- 31/12/2026: Villa Creta em 3D no lugar do terreno (Rua Affonso Celso Dias), com 4 plantas para andar por dentro. Luz da noite calculada na placa para o Creta e o Zafira. Página dos prédios virou uma só (predio.js).
- 31/12/2026: v42, a pedido do Jackson: régua da noite para o dia embaixo com os botões de girar, filtros no topo e busca por voz.
- 31/12/2026: v43: régua começa às 18h (noite) e termina às 18h do dia seguinte (dia), com os horários embaixo. Corrigida a piscada preta: o ajuste de nitidez limpava a tela depois de desenhar; agora é antes (teste: de 2 quadros pretos para 0).

## 31/12/2026 · v44 · trabalho, vídeos, comentários e contador
- `gente.py` roda depois do `layout.py` e antes do `monta.py`. `tempo.py` gera `cid/tempo.bin` (628x628, minutos de carro sem trânsito).
- Vídeos: `cid/videos.json` é a base; o Jackson acrescenta pelo app /acessos (coleção `sites/jacksonpires/mapavideos`).
- Comentários: visitante grava em `privado/jacksonpires/mural`; só aparece no mapa depois que o Jackson publica (`sites/jacksonpires/mural`). Nunca inventar comentário.
- Contador: `JP.mapa(tipo, nome)` em `jp.js`, lido no app /acessos.
- Teste: `gt.py x d|m` com emulador do Firestore na 8085.

## 31/12/2026 · v45 · temas por cor, casa e trabalho, tour dos empreendimentos
- Pedido do Jackson: saíram os botões Lugares e Comércio. `temas.py` (depois do `gente.py`) mostra 17 temas, cada um com sua cor, em todo bairro, zona ou lugar aberto, com legenda e total. Tocar num tema isola e lista os nomes.
- Meu trabalho: primeiro o bairro onde mora, depois o trabalho, de carro ou ônibus. Ônibus: 3 pontos mais perto (OpenStreetMap); linha e horário abrem no Google Maps, porque não há fonte aberta da Urbes.
- Tour só passa pelo que está em `LANC` (hoje Zafira e Villa Creta). Empreendimento novo em `LANC` entra sozinho.
- Ordem: cine, layout, gente, temas, monta. Teste: `ver.sh`.
- Ônibus de verdade (31/12/2026): `urbes.txt` tem as 134 linhas da consulta oficial de itinerários da Urbes (rua por rua). `urbes.py` cruza com as ruas e os 2.017 pontos do OpenStreetMap e gera `cid/linhas.json` (1.840 pontos com linha). O mapa mostra linha direta ou uma troca, onde pegar e onde descer.
- Conferido no Google Maps: São Bento (160), Wanel Ville (250 e 63), Éden (31), Vitória Régia (110 e 200). Nada foi copiado do Google. Refazer a coleta quando a Urbes mudar linhas.

## v46 (01/01/2027)
- Como chegar: origem, ate 5 destinos, carro, onibus e a pe, caminho nas ruas (rota.js, rota.css, malha.py). Um depois do outro, comparar, melhor ordem.
- Saiu o Tempo (previsao).
- Abertura mais rapida (leve.py, roda depois do temas.py): pred.bin enxuto (1,9 MB no lugar de 4), tudo baixa junto, foto Z13 no celular, webp e bin guardados 7 dias. Mudou um .bin ou .webp? Suba o ?v= dele no codigo.
- Ordem: cine, layout, gente, temas, leve, monta.
- 01/01/2027: Léo, Centro, ramo `mapa-leo`. Diferenças para a cidade real: (1) topo de prédio e loja era borrão de satélite; (2) fachada dos prédios altos toda igual, sem lado cego nem faixa de concreto; (3) térreo sem cara de loja nem galeria. Resolvida a 1: telhado baixo de telha ondulada, metálica ou de barro, com mureta, e laje nos prédios altos (`telhado.py`, roda por último em cima do cidade.js; vale para a cidade toda). Cores sorteadas por prédio, não são a cor exata de cada um. Peso no teste sem placa: de 0 a 6% a mais. FALTA medir os quadros por segundo no notebook do Jackson, porque o Chrome parou de responder. Não abri foto do lugar: a comparação foi com o mapa no ar e com texto. Fontes: teses da USP sobre o Centro (teses.usp.br, tde-12092014-152443 e tde-20240909-104535) e Vitruvius minhacidade 241.02, lidas em 01/01/2027. 2 e 3 ficam para as próximas rodadas.

## 01/01/2027 · Tião · teste da v46 (ramo `mapa-tiao`)
- **Velocidade no notebook do Jackson: NÃO MEDIDA.** O link de teste abriu em /cidade/ por volta das 9h05, mas a aba parou de responder logo na abertura (nem imagem nem comando por mais de 2 minutos). Depois o Chrome todo não respondeu, e por volta das 9h45 a extensão desconectou. Não dá para dizer se foi o mapa ou o PC. A v46 ainda não tem medição no Chrome dele: a última é da v40 (Raposo 40 de dia; Centro 26 de dia e 20 de noite). Medir antes de publicar outra versão. A aba de teste pode ter ficado aberta.
- Testado no Chromium daqui (código do ramo, 1280x720 e 390x780, com foto de satélite e relevo de mentira e placa por software, então quadros por segundo daqui não valem): /cidade/, /zafira/ e /lancamentos/ abrem, sem erro no console e sem tela preta. Funcionam: busca de bairro, rua e lugar, Voltar, Furtos, Alagou, Como chegar (carro e ônibus), Vídeos, Comentários, Imóveis, Lançamentos, hora (régua, 4 horários, Ver o dia passar, Hora de agora), girar, Passear, Tour, cartão do Zafira, link das plantas, planta Tipo A e noite do Zafira.
- Não testado: o link publicado em si no Chromium (a rede daqui não abre web.app), busca por voz, Onde estou, Andar por dentro da planta, envio de comentário e WhatsApp.
- Peso de um quadro, para comparar depois (chamadas / mil triângulos, 1280x720, 12h30): cidade 262 / 2.351; Centro 236 / 2.717; Zafira 149 / 2.738; Raposo 162 / 2.378.
- Consertado (v47): o texto de dentro da busca aparecia cortado ("Bairro, rua, farn") no PC e no celular. Agora é "Buscar", também quando escolhe zona.
- Para a Maia priorizar: no celular (390x780), com Furtos, Alagou, Imóveis ou Lançamentos ligado, a barra da direita encolhe e corta Imóveis ao meio; Lançamentos some e só aparece rolando a barra.
- Saíram do mapa, por isso não testei: Lugares e Comércio (v45) e Tempo (v46).
- Link de teste vence em 30/01/2027: faltam 29 dias.

- 01/01/2027: Nando, ramo `mapa-nando` (v47): emenda do chão com a rampa dos viadutos na cidade toda. Eram 193 pontas com fresta de 0,5 m ou mais, ficou 1, na medição por geometria (`nando/emenda.py`). Mesma largura, ângulo, altura, faixa e luz dos dois lados; 4 pares de viadutos seguidos (Raposo leste e Castelinho) viraram um só; 4 pedacinhos de rua do OpenStreetMap voltaram. Triângulos das vias: 182.202 para 182.292. Nenhuma casa nova na pista, nomes no lugar. Mudou `pontes.py` (agora só troca r, vd e vp do cidade.json), `cidade.js` e `cidade.json`; quem remontar pelo cine.py precisa levar o EM e o fitas novos do `cidade.js`. Testado com relevo e satélite de mentira (sem rede), falta ver no satélite de verdade. Pendente: 14 pontas fora do limite (Raposo entre x=-336 e 281), alça solta embaixo do Viaduto Marcos Jacob. Próxima: cruzamentos e alças em bico. Fonte: OpenStreetMap.

- 01/01/2027: Bia: imóveis por bairro refeitos com a regra do cid.py, de 3.792 para 3.667 (3.452 em bairros do mapa + 215 fora). Dados do site baixados em 01/01/2027 (mundo.json até 29/12/2026, wd.json até 30/12/2026). Aluguel não entra na regra. O resid.json não está no repositório: 65 imóveis foram casados pelos nomes já guardados no cid_k.json. Imóvel em ponto não existe no cidade.json (a última coluna é de lugares), nada mudou nela. Ramo `mapa-bia`.
- 01/01/2027: Zeca. Entrou 1 mercado: Rede Bom Lugar, Jardim Nikkey, aberta em 23/12/2026 (ponto aproximado: meio da Rua Hélio Vanderlei Miceli Leonotti, o nº 20 não está no OpenStreetMap). Base do OpenStreetMap de 01/01/2027 12:05 UTC igual à do mapa: nada novo, sumido ou mudado. Lopes Supermercados segue no mapa: foi vendido ao Chimar (out/2026), falta confirmar se já trocou a placa. A busca original não pediu lanchonete, café, bar e clínica veterinária (uns 160 lugares com nome), fica para o Jackson decidir. Ramo `mapa-zeca`. Fontes: saoroquenoticias.com.br (31/12/2026), supervarejo.com.br (28/12/2026), gironews.com (22/12/2026), superhiper.com.br (28/10/2026), OpenStreetMap.

- 01/01/2027: Duda, primeira rodada. 6 lançamentos em Sorocaba (Magnum e Planeta), 1 em Votorantim (JCR Garden Ville) e 3 obras oficiais, 2 com ponto. Aba Obras ainda não montada (precisa de 5 bem localizadas). Zafira e Villa Creta seguem como lançamento na página inicial da JCR. Ramo `mapa-duda`, fontes em `lancamentos-e-obras.json`.

## v48 (01/01/2027) PRONTA E AINDA NÃO PUBLICADA. Maia: os seis ramos da semana já foram juntados aqui, falta só testar e publicar no link de teste
- Botão Em obra (`obras.py`, roda por último): 79 obras em vermelho, com contorno, ponto de longe, cartão, previsão e link da fonte. 16 com fonte da Prefeitura, construtora ou imprensa. O resto é o que o OpenStreetMap marca como em obra de novembro de 2025 para cá.
- Ficaram de fora: dique do Mineirão (só anunciado), delegacia da PF (licitação), Villaggio Dumont (a página mostra só o endereço do decorado), Ecco Esplanada (fica em Votorantim), Vila Algarve (previsão de 08/2025). Zafira e Villa Creta estão como lançamento na JCR.
- Os percentuais da página do Villa Creta são iguais aos do Green Life: não usar.
- Duda: atualizar a lista em `obras.py` e subir o `obras.json?v=`.


## v50 (01/01/2027, 11h40): imoveis e escolas
- `imoveis.py`: cartao do bairro e da zona mostra os imoveis (fotos, tipo, comprar/alugar) e o link ja filtrado. Bia: ao atualizar o estoque, rodar imoveis.py e subir `imoveis.json?v=`.
- `escolas.py`: botao Escolas. 138 publicas com Ideb (14 notas sao de edicao anterior, o cartao avisa) e 5 particulares pelo Enem 2025. Para mudar dado: editar dados/escolas.json ou a lista T, rodar o script e subir `escolas.json?v=`.
- Nada publicado ainda. Em andamento: 8 lancamentos novos em 3D (Mirage Itavuvu, Mirage Clube de Campo, Apoena, Morada do Horto, Morada Boa Vista, Campos Dourados, Lago de Davos, Ecivitas Alteza) em `colab/lanc`.


## v51 (01/01/2027, 12h40): 8 lancamentos em 3D e capricho nos 200 m em volta
- `colab/lanc/lanc.py` (7 predios), `alteza.py` (bairro), `tudo.py` (assa dia e noite). Caderno: `colab/lancamentos.ipynb`, sai `lancamentos-3d.zip` com a mesma pasta de `mapa3d/lanc`.
- O que esta em `mapa3d/lanc` foi assado SEM placa (1024, 24 amostras). FALTA rodar o caderno na placa do Colab (2048, 256), trocar a pasta (nao apagar os ent.json) e subir `V_='?v=2'` no lanc3d.py.
- `lanc3d.py`: ficha, carregador, tira as casas do terreno. Para mexer no carregador: voltar o cidade.js do commit ef742c5 e rodar de novo. `entorno200.py`: calcada, guia, faixa, poste, arvore, carro e lugares vistos no satelite (rodar depois do lanc3d.py).
- Posicoes: Boa Vista pelo contorno do OSM; Horto, Dourados, Davos, Clube de Campo e Itavuvu pela implantacao do book + satelite; Apoena pelo endereco; Alteza com erro medio de 15 m.
- Chute assumido: andares do Mirage Itavuvu (24) e do Boa Vista (22) contados na imagem, nao escritos na ficha. Implantacao do Boa Vista e aproximada (o book nao traz).


## v52 (01/01/2027, 14h) cinema nos lançamentos
- `lanc_cine.py` (chamado pelo `lanc3d.py`): no material dos prédios (Zafira, Creta e os 8 novos) entrou reflexo de nuvens e do chão no vidro, brilho largo do sol, luz de borda com a cor do céu, degradê de base para topo e curva de contraste.
- Sombra das torres caindo na rua e nos vizinhos: uma malha leve por lançamento, na direção do sol da luz assada (`sol` no `cena.json`, 32 graus, Itavuvu 62). Some à noite.
- Botão "Passeio de cinema: do dia até a noite" no cartão de cada lançamento: a câmera dá a volta em 6 pontos e a hora vai de 15h24 até 20h18. Volta a hora de antes ao terminar. Vinheta escura nas bordas durante qualquer tour.
- Testado no computador (sem erro de shader). Falta: medir fps no celular de verdade, e a parte de deixar a cidade mais leve para abrir.

## v53 (01/01/2027, 18h) leve, sem bolinhas e com trava
- `limpa.py`: alfinete colorido so aparece ao tocar num tema. Em obra sem ponto e so com as 17 obras confirmadas (as marcadas `o` no obras.json, so do OpenStreetMap, ficam escondidas).
- `leve2.py`: celulas de 750 m (1000 no celular) com esfera justa, casa de longe com 19 pontos, ao rarear ficam as maiores. Celular: satelite Z12, relevo Z11, mascaras de 1024. Pedidos na abertura: 93 para 38.
- `protege.py` (roda por ULTIMO, sempre que mudar qualquer .js): trava de dominio do site, avisos de direitos, pagina /direitos/ e `.pub.js` embaralhado. O m.sh publica o `.pub.js` no lugar do `.js`. Precisa do terser em /home/claude/nmt (npm i terser).
- Ordem: git checkout do cidade.js limpo (9fdcef2), limpa.py, leve2.py, protege.py.
- ATENCAO: o travas_firebase.py do site manda microphone=(). Quando o mapa for para o site, liberar o microfone em /cidade/ ou a busca por voz para.

## v54 a v57 (01/01/2027)
- v54: 15 plantas por dentro em 7 lancamentos (colab/dentro).
- v55: pagina /dentro/ virou predio inteiro igual ao Creta (`predio_todos.py` gera dentro.js a partir do creta/predio.js; `dentro/viz/` = casas e ruas em volta). Nova rodoviaria e IFSP (`colab/lanc/publico.py`, `publico3d.py`), capricho no viaduto do Itangua, tour por tudo.
- v56: Cidade dos Autistas fora ate sair projeto oficial (modelo guardado em publico.py, funcao `auti`). Ruas ligando cada projeto na pista (`cj['lig']`).
- v57: modo jogo (`dentro/jogo.js`): direcional, torre, elevador ou escada, corredor, apartamento; rodoviaria por dentro (`rodop`, desenho ilustrativo). Varios videos por bairro (`videos_ig.py`). Dedo para cima olha para cima.
- Ordem: publico3d.py, predio_todos.py, protege.py. Luz com chuvisco: limpar com OIDN (`limpa_luz.py`).

## v58 (01/01/2027)
- Aba Vídeos: os bairros com vídeo sobem juntos, mais a nova rodoviária e o IFSP. Zonas e prédios ficam no chão e sem etiqueta (videos_sobe.py).
- Vidro com sala e cortina atrás, reflexo de céu e cidade; parede com grão; cor mais viva (textura.py).
- Decoração dos apartamentos em colab/*/decora.py: painel ripado, quadros próprios, cortina, pendente, tapete. Luz assada no ambiente e limpa com limpa_luz.py.
- Selo amarelo "Interior ilustrativo. Móveis e decoração não inclusos." em toda tela de dentro (selo.py, depois do predio_todos.py e antes do protege.py).

## v59 (01/01/2027)
- Entrada direta no apartamento (sem elevador; rodoviaria mantem). Arrastar para a esquerda vira para a esquerda.
- `arvore.js`: arvore com folha, vento, folha caindo e no chao (Creta, Zafira, /dentro/ e em volta dos lancamentos no mapa). Arvores da cidade toda balancam.
- `negocios.py` + `cidade/negocios.json`: negocio parceiro com pino, busca, cupom e nota de 1 a 5; comentario em obra e lancamento; fila de bairros sem video mais comentados.
- Silvana: pino aproximado (`ap`), falta endereco, fotos da sala (`f`) e ok dela.
- firestore.rules e deploy/acessos aceitam nota (`e`) e "foi atendido" (`a`). So publicar depois do "pode ligar".
- Pendente do Colab: torres-3d.zip (fachada nova do Mirage), decoracao.zip, rodoviaria-3d.zip.

## v60 (01/01/2027)
- Rodoviaria refeita pela imagem oficial (noticias.sorocaba.sp.gov.br, 26/12/2022): vidro escuro por fora (uniform `den` no vidro do planta.js), forro de madeira, verde caindo da laje, onibus com rodas, pessoas, patio claro.
- IFSP refeito pela foto do Portal Porque (05/2026): faixas em dois verdes e branco, bloco A com placas, torre de agua.
- Mirage com a fachada nova. Casinha da frente fora (mapa e pagina). Loja vizinha baixa e branca.
- Travamento: resolucao ajustada sozinha em /dentro/, creta e zafira (AQ); no mapa, um modelo por vez (self.CRG) e foto de perto so quando o passeio para.
- Assado no ambiente do Claude (1536 a 2048, 10 a 14 amostras + OIDN). Codigo: colab/lanc/publico.py, mapa3d-fonte/v60.py.

## v61 (01/01/2027)
- Aba Videos no celular: painel menor (31dvh), linhas de uma altura so, para o mapa aparecer.

## v62 (01/01/2027)
- Botoes de girar do mapa: o da esquerda gira para a esquerda. Medido todo o resto (dedo e direcional) no celular: certo.
- `dentro/vida.js`: gente andando, na fila, sentada e comendo na rodoviaria; onibus chegam, entram de re, esperam e saem. Horario (FA) buscado para nao haver encontro; se mudar as vagas vazias, refazer.

## v63 (01/01/2027) Silvana na rodoviaria e Studio no mapa
- dentro/vida.js: espaco da Silvana no saguao (x 6,4 a 15,6, z 15,8 a 20,6), ela, cliente na cadeira, atendente, fila, telas de anuncio que trocam a cada 7 s. Parede bate no modo andar (`VIDA().solido`). Botoes "Falar com a Silvana" e "Instagram dela" perto do espaco (jogo.js).
- cidade.js: `studio(o)` desenha o Studio; negocios.json com `st,r,e,tel,ig,msg`. Clique no modelo ou no nome abre o cartao. Posicao aproximada, sem bloco nem apartamento.
- Instagram certo: silvanaassafestetica (o silvanaassafsobrancelhas nao existe mais).

## v64 (02/01/2027) tela preta na rodoviaria
- O primeiro quadro pode vir com hora anterior ao carregamento: dt negativo quebrava o caminho do onibus e parava tudo. dt agora nunca e negativo, e erro em vida.js nao derruba mais a tela.
- REGRA DE TESTE: alem dos testes com reduced_motion, rodar sempre /tmp/br.py e /tmp/neg.py (animacao ligada e primeiro quadro atrasado). Copia em mapa3d-fonte/teste_quadro.py.

## v65 (02/01/2027) protecao
- Segunda trava dentro do cidade.js, LICENSE, prova de data no m.sh (guarda em ~/provas do Cloud Shell). Repositorio fica publico por decisao do Jackson.

## v66 (02/01/2027) rodape
- Creditos em uma linha de 9 px (Esri e OpenStreetMap precisam ficar a vista). O resto abre no botao "Fontes". Paineis do celular desceram para 28 px do fundo.

## v67 (02/01/2027) descricao do bairro
- Pedido do Jackson: furto, alagamento e escolas sairam dos botoes e da busca. Agora aparecem como descricao no cartao quando o bairro sobe (`desc()` e `XT.escB`).
- Escolas: no bairro e as mais perto, com Ideb (publicas) e Enem 2025 (publicas e particulares). `escolas2.py` junta dados/enem2025.json (81 escolas, 27 particulares). Sesi Mangal e Colegio Unico ficaram fora: sem lugar certo.
- NAO sugerir "menos furto" como filtro ou pergunta do "Achar meu bairro".

## v68 (02/01/2027)
- Tela limpa: busca em pílula, faixa de botões que desliza, ícones na lateral, dia e noite atrás do botão de sol (celular). Abertura com a câmera descendo do céu.
- Achar meu bairro (modo `ach`): valor, quartos e casa ou apartamento; acende 3 bairros; WhatsApp vai com as respostas.
- Cartão do bairro: resumo (a partir de quanto, minutos até o Centro), Quero morar aqui, Quero vender aqui; no celular puxa com o dedo (p, médio, c).
- Velocidade: de longe os prédios viram um desenho só (LJ1): 468 desenhos por quadro viraram 29 no celular. Resolução baixa mais cedo se ficar abaixo de 37 quadros por segundo e o aparelho lembra (localStorage qual1). Parado no celular, desenha metade dos quadros.
- `v68.py` aplica tudo em cima da v67. Rodar uma vez só.

## v69 (02/01/2027)
- IFSP por dentro: `colab/lanc/ifsp_dentro.py` (modelo), `v68if.py` (pagina e atalhos no mapa). Assado aqui em 2048 com 14 amostras e limpo com `limpa_luz.py` (limpar tambem o chao). Interior ilustrativo.
- Turma dancando no hall: `dentro/danca.js` + `danca.bin` (13,6 KB a 15 quadros/s). Passos tirados do video do Jackson com MediaPipe Pose (`danca_passos.py`), avatares originais. Som original em Web Audio, 85 bpm. `PR.musica` aceita um arquivo licenciado. Ordem: v68, v68if, v68danca, fotos_bairro, protege.
- Foto propria de 20 bairros para a previa do WhatsApp: `fotos_bairro.py` gera `b/<bairro>/`. O `__H__` vira o endereco do site no m.sh.

## v70 (02/01/2027)
- Rodoviaria: botao Ligar a musica, viola original (`viola.py` gera `dentro/viola.mp3`, 83 s, repete sem corte). Baixa so quando a pessoa aperta.
- IF: botoes Dancar junto e Ligar o som aparecem ja na entrada.
- Musicas comerciais (videos do TikTok) nao entram sem o arquivo oficial e a licenca escrita para site.

## v71 (02/01/2027)
- IF: a turma danca no patio, em frente a porta. Entrada do passeio mais longe para ver a roda inteira. Duas pessoas paradas sairam do modelo (`v71.py`).
- Rodoviaria: violeiro sentado na praca da frente (mesmo `danca.js`, com `viola:1`), mao direita dedilha e a esquerda anda no braco. Som fica mais alto perto dele. `v71.py` roda uma vez so.

## v73 (02/01/2027)
- Cor de cinema: `cor.js` poe o acerto de cor no fim de cada programa da placa (troca o `main` ao compilar), sem passada extra. Natural, Cinema (padrao), Dourado, Frio, Filme, Preto e branco. No mapa so vale no passe final.
- `?musica=1` no /dentro/ mostra Usar minha musica: declaracao, arquivo do aparelho, toca so ali. Nada vai para o servidor.
- Corrigido: com a resolucao caindo no celular, a camera do passeio perdia o angulo (v73b.py).
- Patio do IF no modelo (`ifsp_dentro.patio`): piso de placas, roda de danca, bancos, canteiros e postes. Assar em 4K no Colab: `colab/melhorias.ipynb`.

## v74 (02/01/2027)
- Rodoviaria: Ouvir a original abre o tocador oficial do YouTube numa janelinha visivel (`dentro/original.js`, `PR.original` = {v,t}). Video qqe9CBj8rl0, canal Almir Sater - Topic, incorporacao liberada no oEmbed. Nada copiado.
- `recebe_colab.py` recebe o melhorias-3d.zip. Ao trocar lazer/chao, subir o `V='?v=6'` do dentro.js: webp e bin ficam 7 dias no cache.

## v75 (02/01/2027): so nos predios separados
- `v75.py`: ceu novo (`ceuB`), nuvem que anda, sombra de nuvem, ar com profundidade (`ZM.NB`), parede com relevo fino e encardido, gramado natural. Creta, Zafira e /dentro/. Celular usa conta mais curta (`CL`). O mapa da cidade nao mudou.
- `colab/predios.ipynb`: 6 predios do /dentro/ em 2K com `TARDE=1` (sol baixo e quente). Entra em `mapa3d/lanc/<k>x` com `PR.dir`. Ver `/tmp/foto.py` no fim do nome T.
- Colab so aceita 1 sessao com placa por vez. Tela desconectada nao quer dizer que a rodada caiu: clicar em Reconectar.
- v76: `v76.py`. O Jackson nao quis telao novo na praca: o tocador do YouTube entra nas 4 telas de anuncio que ja existem (`f.telas` em vida.js, `ORIG.telas` em original.js), so com CSS. Botao `Ver na tela grande`. Fora das telas, janelinha. Plateia do violeiro em danca.js (`assiste`): palma, balanco, celular, braco para cima.
- `recebe_predios.py`: encaixa os zips do predios.ipynb em `lanc/<k>x`, testado com o Horto.

## v77 (02/01/2027): notebook e caixa de som; Veredas
- Rodoviária: notebook na mesinha ao lado do violeiro, caixa de som do lado, e o vídeo do YouTube abre na tela do notebook. IF: notebook e som na frente da turma que dança (tela com barras, falta o nome da música).
- Residencial Veredas (MRV) a partir do book: 3 torres, lazer, portaria e plantas 44,17 e 43,56. Página /dentro/?p=vere. Luz feita no Colab (colab/veredas.ipynb), encaixe com recebe_veredas.py. Falta: ficha própria no mapa e em Lançamentos, entorno de 200 m.

## v78 (02/01/2027): música começa sozinha
- Ao entrar na rodoviária (YouTube) ou no IF (batida própria), a música liga sem apertar "Ouvir". Pelo botão "Andar como num jogo" toca na hora; abrindo direto pelo link, o navegador segura o som e o primeiro toque em qualquer lugar já liga. Quem fechar fica sem música até entrar de novo.

## v79 (02/01/2027): música discreta
- O tocador do YouTube não abre mais sozinho. Entra só o som, baixo, com um ícone pequeno de liga e desliga. O vídeo só abre perto do notebook, se a pessoa pedir, e fecha quando ela sai. Lugar para MP3 licenciado: "mp3" na ficha rodo, "musica" no IF.

## v80 (02/01/2027): plantas sem porta
- Pedido do Jackson: todas as 29 plantas sem folha de porta nos quartos e banheiros, passagem mais larga para andar. A porta de entrada do apartamento fica. `sem_porta.py` tira do arquivo pronto; `colab/sem_portas.ipynb` refaz a luz sem a sombra da porta.

## v81 (02/01/2027): andar dentro do apartamento
- Controle para o lado vira a pessoa (antes andava de lado), frente e trás andam. Nas quinas ela desliza e acha a porta. Tocar no chão leva até o ponto. Botão "Ir para um cômodo" leva andando. Rodoviária e IF continuam como estavam.

## v82 (02/01/2027): Veredas como jogo, no mapa e em Lançamentos; turma do IF na quina
- Veredas: `passeio` e `entradas` na ficha ligam o passeio por fora (portaria, placa laranja, apartamento, volta). Controle vira como dentro de casa. Os outros prédios continuam entrando direto.
- Veredas entrou no mapa (`vere_mapa.py`), em Lançamentos e no entorno de 200 m, sem preço.
- IF: turma, notebook e som em [-29, -22.2], na quina do prédio da frente (print do Jackson). Falta o link do clipe: `"original":{"v":"ID","t":"Nome"}` na ficha ifsp liga o botão Ver o clipe no notebook.

## v83 (02/01/2027): toque na tela em todo lugar
- Tocar no chão leva a pessoa até lá também no IF, na rodoviária e no condomínio (antes só no apartamento), com anel laranja no ponto. Com um dedo no direcional, o segundo dedo olha em volta (testado com dois toques).

## v84 (02/01/2027): Bate Coxa no notebook do IF
- Saíram as placas Esquerda e Direita e a faixa Pensa diferente, a pedido do Jackson. Não trazer de volta.
- Clipe oficial JwY-gRQ57ys no tocador do YouTube, na tela do notebook, que agora olha para quem chega. Começa no primeiro toque. Longe da tela por 6 s, fecha.

## v85 (02/01/2027): site completo no link de teste
- `m.sh`: o link de teste agora e o site inteiro (copia do que esta no ar + botao + mapa em /cidade/). Se faltar a pasta do site no Cloud Shell, sobe so o mapa, como antes.
- `botao3d.py` poe o botao Sorocaba 3D embaixo do Buscar. Nao foi para `deploy/` de proposito: o site real so muda com "pode colocar o mapa".
- `trava_copia.py`: sem copiar texto, botao direito, arrastar, salvar, ver codigo e imprimir, em todas as paginas menos acessos e painel. Entra pelo `m.sh`. Ao liberar o site real, rodar igual e deixar a trava de endereco SEM o endereco de teste.
- `botao3d.py` tambem poe "Ver em 3D" nos 10 lancamentos do site com maquete (cartao, vitrine e pagina). Ecivitas Alteza e terreno e nao esta na lista do site.

## v86 (02/01/2027): botao de andar com tudo que existe em 3D
- `#passear` abre um painel com foto (`cidade/pas.webp`, 5x4 quadros de 320x200, na ordem da lista em `P3`): Nova rodoviaria, IF, 10 predios e 8 lugares na rua. Predio novo = linha em P3 + quadro no pas.webp.
- Andar na rua em frente: `comeca('pe',[x,z,0,deX,deZ])` ou `[x,z,raio]` (acha sozinho um ponto de rua sem predio na frente, `veja`).
- Rodoviaria e IF sairam do painel Lancamentos (pedido do Jackson): nao voltar.

## NO AR (02/01/2027): mapa e botao no jacksonpires.com, liberado pelo Jackson
- `no_ar.sh COMMIT` publica so o mapa e o botao. `mapa_site.sh` faz a montagem e tambem roda dentro do `travas_publica.sh` (atualizacao do estoque). Copia de antes em `~/bkp_antes_do_mapa` no Cloud Shell.
- Comentarios e notas escondidos (`sem-com`) e regras de comentario e contador do mapa com `if false` no firestore.rules ate o Jackson dizer "pode ligar".
- LIMITE: Firebase gratis = uns 360 MB por dia no projeto todo. Visita ao mapa gasta 3 a 8 MB. Antes do video viral, tirar os arquivos pesados do Firebase (Cloudflare Pages, conta criada por ele). jsDelivr nao serve: proibe codigo embaralhado e hospedagem geral.

## Cloudflare (02/01/2027)
- Ramo `cdn` = so os arquivos pesados (bin, webp, json, mp3), para o Cloudflare Pages servir de graca. Mudou modelo ou foto do mapa: atualizar tambem o ramo `cdn`.
- `cdn.py PASTA ENDERECO` faz o mapa buscar la e voltar para o site se falhar. Liga quando `mapa3d-fonte/cdn.txt` tiver o endereco.

## 02/01/2027 tarde: Cloudflare ligado
- Projeto Pages `sorocaba3d`, ramo `cdn`, endereco https://sorocaba3d.pages.dev (gratis). Outros ramos nao publicam la.
- `mapa3d-fonte/cdn.txt` guarda o endereco. Apagar esse arquivo e publicar de novo volta tudo para o Firebase.
- Mudou .bin, .webp, .json ou .mp3 do mapa: atualizar tambem o ramo `cdn`, senao o site usa o arquivo velho.
- Publicado no jacksonpires.com as ~16:15 de 02/01/2027 (commit 798ce4c, FIM-NO-AR). Conferido: cidade, IF, rodoviaria, Veredas, Zafira e Creta puxam tudo do Cloudflare.
- Medido depois: pagina inicial ainda gasta ~1,4 MB por visita no Firebase (fundo.mp4 695 KB, wd.json 298, mundo.json 122), ~250 visitas novas/dia no limite de 360 MB. O mapa direto (/cidade/) gasta ~0,1 MB.
- Satelite da Esri: ~220 quadradinhos por abertura no computador; cota gratis de 2 milhoes/mes, perto de 9 mil aberturas/mes.
- Falta o sim do Jackson para mandar o video da capa e as imagens da pagina inicial para o Cloudflare.

## 02/01/2027, 16:05 a 16:20: so a cor Frio e jogo em 3a pessoa
- "A cor deixa frio e excluir o resto": `cor.js` ficou so com Frio, igual para todo mundo, e o botao Cor saiu (nao ha o que escolher).
- "No jogo coloca na 3 pessoa": `v91_terceira.py`. Boneco ilustrativo proprio (BN), anda, corre, dobra joelho e cotovelo. Camera atras; raio nas paredes encurta a distancia. Em lugar apertado (menos de 1,1 m) a camera vai para os olhos dele e volta com 1,35 m.
- No "Dancar junto" some o boneco, porque a danca ja tem o dela. Partida do Instituto foi para o lado do notebook.
- O ponto de partida do Instituto fica no `ini` do dentro/index.html: [-28.9,-15].

## 02/01/2027, 16:40: sons no jogo
- "Vamos inserir sons sonoros": `v92_sons.py` (SN no jogo.js). Tudo gerado no codigo, sem arquivo e sem licenca: passo por piso (rua, corredor, apartamento), vento, passaro de dia, grilo de noite, conversa na rodoviaria, onibus por distancia, aviso "din don", porta, elevador e clique.
- Botao de alto-falante no lugar do antigo Cor; a escolha fica salva. O botao da musica virou nota musical. Com musica ligada o ambiente abaixa.
- Os sons curtos sao agendados com folga igual ao tempo do quadro, senao somem em aparelho lento.
