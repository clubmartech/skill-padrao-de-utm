---
name: padrao-de-utm
description: >-
  Padrão único de UTM para toda comunicação que leva tráfego ao site: origem e mídia que o GA4
  reconhece (canal previsto antes de publicar), campanha por ação com padrão de nome, conteúdo pela
  posição do link, normalização (minúsculas, hífen, sem acento), nunca UTM em link interno, nunca
  dado pessoal, e registro de cada link por ação. Use para "gera a UTM", "link com UTM", "qual
  utm_source", "padroniza as UTMs", "UTM da newsletter", "UTM da campanha", "esse link está certo?",
  "por que caiu em Unassigned", "registro de campanhas". NÃO use para implementar tag ou evento
  (`dados-e-metricas`) nem para atribuição e relatório de performance (`dados-e-metricas`).
license: MIT
metadata:
  author: "Dionatha Rodrigues - Club Martech"
---

<!-- INTERFACE:BEGIN -->
## Interface de entrada e passagem

Consulte [o contrato desta skill](references/interface.md) quando precisar escolher contexto, formato ou encaminhar o resultado. Ele define entrada, saída, limites e relações; o método específico continua abaixo.
<!-- INTERFACE:END -->

## Antes de começar: contexto do projeto

Esta skill se adapta ao seu negócio pelo arquivo de contexto do projeto (`CONTEXTO-DO-PROJETO.md` na raiz do projeto, ou o caminho em `CONTEXTO_PROJETO`). Campos que ela usa: `marca.site`, `canais.ativos`, `canais.esp`, `dados.analytics`, `dados.padrao_utm`, `utm.registro_de_campanhas`, `utm.dominios_proprios`, `utm.gerador`, `utm.taxonomia_de_origens`, `utm.plataformas_com_custo_importado`.
Se o arquivo não existir ou faltar um campo necessário, pergunte ao usuário só o que faltar para a tarefa atual e ofereça gravar no arquivo (modelo em `references/contexto-do-projeto.md`). Nunca invente valores.

# Padrão de UTM — um link, uma ação, um canal previsto

UTM inconsistente não dá erro: dá **relatório errado em silêncio**. `email-marketing` em vez de `email`, `meta-ads` em vez de `facebook`, `Black_Friday` em uma peça e `black-friday` em outra — cada variação vira uma linha separada ou cai em "Unassigned" no GA4, e ninguém percebe até a decisão de verba sair torta. Este padrão existe para que a mesma ação, em qualquer canal, chegue ao analytics com os mesmos valores.

O vocabulário de canais abaixo é o do GA4 (a ferramenta de analytics mais comum). Com outra ferramenta (Matomo, Plausible, Adobe Analytics etc.), o princípio é o mesmo (valores fixos, normalizados, previsíveis), mas a regra que transforma origem + mídia em canal é outra: confira a classificação da sua ferramenta (`dados.analytics`) antes de adotar os nomes.

## As cinco regras

1. **`utm_source` é a plataforma onde o clique acontece, com o nome que o GA4 reconhece** (`google`, `facebook`, `instagram`, `linkedin`, `youtube`, `twitter`, `tiktok`, `whatsapp` ou o app de mensagem que você usa, `email` para e-mail próprio). Nunca `plataforma-ads` (`google-ads`, `meta-ads`): o GA4 não conhece esses nomes e o tráfego cai em "Paid Other". O nome da ferramenta de disparo (ESP) só entra como origem quando a mídia for `email`.
2. **`utm_medium` é o tipo de tráfego, no vocabulário do GA4** (`cpc`, `paid-social`, `paid-video`, `display`, `social`, `organic`, `referral`, `newsletter`/`automacao`/`transacional`/`promocional` com origem `email`). Mídia que é nome de plataforma (`whatsapp`, `github`) é legado: não classifica.
3. **`utm_campaign` é a ação, e a mesma ação usa a mesma campanha em todos os canais.** Pontual: `aaaa-mm-<acao>`. Perene: `perene-<acao>`. Série recorrente: `<serie>-aaaa-mm-dd`. Evite `shop`, `shopping` e `cross-network` no nome: o GA4 usa essas palavras para mudar o canal.
4. **`utm_content` é onde o link está dentro da peça** (`botao-principal`, `link-texto`, `rodape`, `link-bio`, `descricao`), com sufixo `-a`/`-b` em teste A/B. **`utm_term`** só para palavra-chave de busca paga ou segmento de público (`seg-<slug>`).
5. **Texto normalizado:** minúsculas, sem acento, hífen no lugar de espaço e underscore, só `[a-z0-9-]`.

## O que nunca fazer

- **Nunca UTM em link interno** (do site para o próprio site). No GA4 isso abre uma sessão nova e apaga a origem real de quem chegou. Clique interno se mede por evento, não por UTM.
- **Nunca dado pessoal em UTM** (nome, e-mail, telefone, ID de cliente): a URL fica em histórico, log e analytics de terceiros.
- **Nunca inventar origem ou mídia fora da biblioteca.** Faltou combinação? Proponha a inclusão na biblioteca, com o canal previsto do GA4, antes de usar.
- **Nunca reescrever a campanha de uma ação já em curso.** Errou o nome? Corrija para frente e registre o de-para.
- Em mídia paga com autoatribuição (ex.: `gclid` do Google Ads), a UTM manual é ignorada pela própria plataforma: vale para link fora do anúncio.
- **Nunca variar origem ou mídia de anúncio cujo custo é importado no analytics.** A importação junta custo e sessão por origem + mídia + data, com maiúsculas contando: valor fora do cadastrado deixa o custo sem sessão, em silêncio. Desligue a UTM automática da plataforma quando ela gravar outro valor. Os valores de cada plataforma estão em [`references/contexto-do-projeto.md`](references/contexto-do-projeto.md).

## Processo

1. **Identifique a ação** e confira se ela já tem campanha registrada. Tem → reuse o mesmo valor. Não tem → crie pelo padrão da regra 3 e registre.
2. **Para cada canal da ação**, pegue o par origem + mídia da biblioteca do projeto (não do zero) e confira o **canal previsto do GA4**. Se o previsto não é o canal que a ação quer medir, troque a mídia — não aceite "Unassigned" nem "Paid Other" sem motivo escrito.
3. **Para cada link da peça**, defina o `utm_content` pela posição.
4. **Gere** pelo gerador do projeto (`utm.gerador`) ou por [`scripts/utm.py`](scripts/utm.py), que acompanha esta skill (normaliza e recusa combinação fora da biblioteca), nunca à mão. Exemplo: `python3 scripts/utm.py gerar --url <destino> --canal <canal> --campanha <slug> --conteudo <posição> --registrar --onde "<peça>"`. Sem Python à mão, aplique as cinco regras e confira o canal previsto na tabela de [`references/combinacoes.json`](references/combinacoes.json).
5. **Registre** cada URL final no registro de campanhas do projeto (`utm.registro_de_campanhas`; se não houver, o `scripts/utm.py --registrar` cria um CSV) antes de publicar: data, ação, canal, origem, mídia, conteúdo, destino, URL final, canal previsto, onde foi usada.
6. **Valide a peça pronta**: todo link externo para o site tem UTM do padrão; nenhum link interno tem UTM.

## Referências

| Se a pergunta é… | Abra |
| --- | --- |
| onde fica a biblioteca, o gerador, o validador e o registro de campanhas do projeto; canais; custo importado; DM automática de comentário; de-para dos valores antigos | [`references/contexto-do-projeto.md`](references/contexto-do-projeto.md) |
| quais pares origem + mídia cada canal usa e qual canal do GA4 cada um gera (ponto de partida neutro; ajuste ao projeto) | [`references/combinacoes.json`](references/combinacoes.json) · biblioteca completa de origens, mídias e listas do GA4: [`references/biblioteca-utm.json`](references/biblioteca-utm.json) |

## Conecta com

| Quando o trabalho for… | Vá para |
| --- | --- |
| Implementar tag, evento, conversão, GTM | [`dados-e-metricas`](../dados-e-metricas/SKILL.md) |
| Ler o resultado por campanha, atribuição, "por que caiu" | [`dados-e-metricas`](../dados-e-metricas/SKILL.md) |
| Montar a régua ou o fluxo de e-mail que vai usar os links | [`crm-lifecycle`](../crm-lifecycle/SKILL.md) |
| Processo do funil, cadência e operação de campanha | [`operacoes-marketing`](../operacoes-marketing/SKILL.md) |
| Ferramenta do site que gera UTM em massa (código) | [`ferramentas-html`](../ferramentas-html/SKILL.md) |
| Dado pessoal em link, consentimento | [`governanca-e-privacidade`](../governanca-e-privacidade/SKILL.md) |

## Guard-rails

Gerar, validar e propor combinação: livre. Mudar a biblioteca do gerador publicado ou o registro de uma campanha já ativa: pergunte antes. Nunca coloque dado pessoal em parâmetro de URL.
