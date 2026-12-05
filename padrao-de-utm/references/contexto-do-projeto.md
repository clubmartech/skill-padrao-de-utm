# Contexto do projeto — campos usados por `padrao-de-utm`

Lidos de `CONTEXTO-DO-PROJETO.md` (ou do caminho em `CONTEXTO_PROJETO`). Modelo completo em `_contrato/CONTEXTO-DO-PROJETO.modelo.md`. Campo ausente: pergunte só o que a tarefa atual exige e ofereça gravar.

| Campo | Para que serve aqui | Exemplo neutro | Obrigatório? |
| --- | --- | --- | --- |
| `marca.site` | domínio próprio: link vindo dele para ele mesmo não leva UTM; link de outros sites seus para cá leva (mídia `referral`) | `https://exemplo.com` | sim |
| `canais.ativos` | quais canais precisam de par origem + mídia (e-mail, redes, vídeo, comunidade, mídia paga…) | e-mail, Instagram, YouTube, mídia paga | sim |
| `canais.esp` | ferramenta de e-mail: só entra como origem quando a mídia é `email` | Mailchimp, Brevo, RD Station | opcional |
| `dados.analytics` | define o vocabulário de canais (GA4 é o padrão desta skill) | GA4 | sim |
| `dados.padrao_utm` | link para o registro de campanhas, se já existir | planilha "Registro de campanhas" | recomendado |
| `utm.registro_de_campanhas` | onde cada URL publicada é registrada (uma linha por link) | `registro-de-campanhas.csv` | recomendado |
| `utm.dominios_proprios` | todos os domínios que contam como "interno" | `exemplo.com, blog.exemplo.com` | recomendado |
| `utm.gerador` | gerador/validador do projeto, se não for o `scripts/utm.py` desta skill | `python3 ferramentas/utm.py` | opcional |
| `utm.taxonomia_de_origens` | documento que diz o que cada canal significa no relatório do time | `docs/taxonomia-de-origens.md` | opcional |
| `utm.plataformas_com_custo_importado` | plataformas cujo custo é importado no analytics (exigem valor fixo de origem e mídia) | Meta, TikTok | opcional |

## Sem o campo

- Sem `marca.site` / `utm.dominios_proprios`: pergunte quais domínios são do projeto antes de validar peça ou decidir se um link é interno.
- Sem registro de campanhas: crie um CSV com as colunas `data, acao, canal, origem, midia, conteudo, destino, url_final, canal_previsto, onde` (é o que `scripts/utm.py gerar --registrar` grava) e avise que ele passa a ser a fonte do projeto. Campanha sem registro é campanha que o relatório não acha.
- Sem `dados.analytics`: assuma GA4 e **diga que assumiu**.
- Sem `utm.plataformas_com_custo_importado`: pergunte, antes de gerar link de anúncio pago, se o custo é importado; se for, vale a seção abaixo.

## Onde fica cada coisa (preencha para o seu projeto)

| O quê | Onde | Quem escreve |
| --- | --- | --- |
| Biblioteca de origens, mídias e presets de conteúdo, com as listas do GA4 | [`biblioteca-utm.json`](biblioteca-utm.json); se o projeto tem ferramenta própria de geração, a fonte da biblioteca é a dela e esta é cópia sincronizada | quem mantém a ferramenta; nunca à mão em duas cópias |
| Combinações por canal, com o canal do GA4 esperado | [`combinacoes.json`](combinacoes.json) | à mão, conferido por `scripts/utm.py verificar` |
| Gerador e validador | [`../scripts/utm.py`](../scripts/utm.py) (`gerar`, `validar`, `canal`, `verificar`) ou `utm.gerador` | — |
| Registro de campanhas | `utm.registro_de_campanhas` | `gerar --registrar --onde "<peça>"` |
| Taxonomia de origens (o que cada canal significa no relatório) | `utm.taxonomia_de_origens` | time de dados |

`validar --interno` é para página do próprio site (blog, ferramentas): ali qualquer link para um domínio próprio com UTM é erro.

## Canais → par padrão (ponto de partida)

Resumo de [`combinacoes.json`](combinacoes.json); o arquivo vence. Ajuste ao que o projeto realmente usa.

| Canal | Origem + mídia padrão | Canal no GA4 | Outros pares permitidos |
| --- | --- | --- | --- |
| newsletter | `email` + `newsletter` | Email | — |
| e-mail | `email` + `promocional` | Email | `automacao` (régua), `transacional` (pedido, cobrança), `assinatura` (perene) |
| LinkedIn | `linkedin` + `social` | Organic Social | `linkedin` + `newsletter` |
| Instagram | `instagram` + `social` | Organic Social | formato (story, reels, bio) vai em `utm_content`; DM automática de comentário: `botao-principal` (botão) e `link-texto` (reserva) |
| Facebook (página) | `facebook` + `social` | Organic Social | post e DM automática de comentário, com os mesmos conteúdos do Instagram |
| TikTok | `tiktok` + `social` | Organic Social | bio, descrição e comentário fixado em `utm_content` |
| Threads | `threads` + `social` | Organic Social | `threads` não está na lista de redes do GA4: só a mídia `social` garante Organic Social |
| Perfil da empresa no Google (ficha local) | `google` + `organic` | Organic Search | `perfil` (botão do site), `post-texto`, `botao-principal`; mantém o tráfego em Organic Search |
| YouTube | `youtube` + `video` | Organic Video | `youtube` + `shorts` |
| comunidade (app de mensagem) | `whatsapp` (ou `telegram`, `discord`…) + `social` | Organic Social | ver aviso abaixo |
| mídia paga | `google` + `cpc` | Paid Search | `google`+`display`, `facebook`/`instagram`/`tiktok`/`linkedin`+`paid-social`, `youtube`+`paid-video` |
| parcerias | `partners` + `referral` | Referral | — |
| blog, SEO, landing page, páginas do próprio site | **sem UTM** | — | link interno: mede por evento |

**Aviso de classificação.** No GA4, origem de app de mensagem com mídia `group`, `channel`, `broadcast`, `message` ou `status` cai em **Unassigned**, e `partners` com `co-marketing` também. Por isso a tabela usa `social` e `referral`. Reproduza a regra do analytics do projeto (`scripts/utm.py canal <origem> <mídia>`) antes de criar par novo, e confira no relatório real depois da primeira publicação: a lista de fontes do GA4 muda.

## Mídia paga com custo importado no analytics

Se o projeto importa custo, cliques e impressões de uma plataforma de anúncios para o GA4 (Administrador › Importação de dados), o custo só se liga às sessões quando a URL do anúncio usa **exatamente** os valores cadastrados na fonte: o GA4 junta por `utm_source` + `utm_medium` + data e diferencia maiúsculas de minúsculas. Valor diferente não dá erro: o custo entra no GA4 sem sessão nenhuma ao lado.

| Plataforma (exemplos) | `utm_source` | `utm_medium` | `utm_campaign` | `utm_id` | Onde configurar |
| --- | --- | --- | --- | --- | --- |
| Meta Ads | `facebook` (anúncio no Facebook) ou `instagram` (anúncio no Instagram) | `paid-social` | slug da ação | ID da campanha na Meta | parâmetros de URL do anúncio, no gerenciador de anúncios |
| TikTok Ads | `tiktok` | `paid-social` | slug da ação | macro de ID da campanha do TikTok (`__CAMPAIGN_ID__`) | "Build URL parameters" do anúncio |

Regras:

- **TikTok: desligue a UTM automática da plataforma.** Ela preenche `TikTok` + `Paid`, que não casam com `tiktok` + `paid-social` (ajuda do TikTok, "About UTM Parameters"; confira a versão atual). Preencha os campos à mão.
- **`utm_campaign` continua sendo a ação, igual em todos os canais.** Dê à campanha na plataforma o mesmo slug: assim nome da campanha e UTM batem e o registro acha o link. Não use macro de nome (`{{campaign.name}}`, `__CAMPAIGN_NAME__`) se o nome na plataforma não seguir o slug.
- **`utm_id` é o único parâmetro que pode vir da plataforma.** É opcional para o GA4, mas recomendado: liga o custo à campanha certa, não só à origem do dia. Onde a macro de ID não estiver confirmada na documentação oficial, cole o ID numérico da campanha, que existe desde o rascunho.
- **Meta com posicionamento automático** (o mesmo anúncio no Facebook e no Instagram): não há documentação clara de como o Google reparte o custo entre as duas origens quando a URL tem uma só `utm_source`. Até medir, use `facebook` e confira a taxa de correspondência na tabela de execuções da fonte depois da primeira campanha. Não use `{{site_source_name}}`: ele grava `fb`/`ig`, que não são os valores da fonte.
- **`scripts/utm.py gerar` não gera `utm_id`**: gere a URL pelo script e acrescente `&utm_id=` na plataforma. `validar` aceita a URL com o ID.
- Os valores não se editam na fonte do GA4. Mudar o padrão de origem ou mídia desses anúncios exige apagar e recriar a fonte: decisão do responsável pelo analytics.

## DM automática de resposta a comentário

Quando uma automação (n8n, Make, ManyChat, o recurso nativo da rede etc.) responde um comentário com mensagem privada contendo link, ele precisa de UTM no mesmo padrão: origem = rede (`facebook`/`instagram`), mídia `social`, campanha = a da ação (ou `perene-<nome do conteúdo>` quando o material é fixo) e `utm_content` = `botao-principal` (botão nativo) ou `link-texto` (reserva em texto). A automação deve gerar o link pela **mesma biblioteca** (cópia do `scripts/utm.py` ou chamada a ele), e cada link gerado entra no registro de campanhas (por rotina agendada ou pela própria automação), com `onde` = "DM automática de comentário · <conteúdo>". Linhas de teste ficam de fora do registro.

## De-para dos valores antigos

Valores que costumam existir em projeto sem padrão, e o que fazer com link antigo que ainda circula:

| Valor antigo | Problema no GA4 | Use |
| --- | --- | --- |
| `email-marketing` + qualquer mídia | origem desconhecida; só a mídia `email` vira Email | `email` + `newsletter`/`promocional`/`automacao`/`transacional` |
| `google-ads`, `meta-ads`, `youtube-ads`, `bing-ads` | fora das listas do GA4: anúncio cai em Paid Other | `google`, `facebook`/`instagram`, `youtube`, `bing` |
| `paid_social`, `paid_search` (underscore) | funciona, mas quebra a padronização com hífen | `paid-social`, `paid-search` |
| `x` | o GA4 reconhece `twitter` e `t.co`, não `x` | `twitter` |
| mídia com nome de plataforma (`whatsapp`, `github`, `gemini`, `copilot`) | não classifica | mídia de tipo (`social`, `referral`, `ai-assistant`) |
| convenção `utm_source=<mídia>_<detalhe>` | origem que nenhuma regra do GA4 reconhece | origem = plataforma (regra 1 do `SKILL.md`) |
| `utm_content` = produto | mistura oferta com posição | produto vai na campanha (`2026-10-lancamento-produto`); `utm_content` é a posição do link |

Link antigo já publicado não se reescreve no lugar (quebra o histórico): o relatório agrupa pelo de-para acima, e a peça nova já sai no padrão.

## Regras que valem para qualquer projeto

- **Domínio próprio e domínios irmãos:** liste todos em `utm.dominios_proprios`. Site de outra marca do mesmo dono é origem externa: link dele para cá leva UTM com origem = o domínio e mídia `referral`.
- **Conteúdo do site pode ter autoria de uma pessoa, mas a origem do link é sempre a plataforma**, nunca a pessoa.
- **Sem meta declarada** (`dados.metricas_norte`): o registro de campanhas é o que permite, depois, medir por ação.
- **Dado:** se o analytics exporta para um data warehouse (por exemplo GA4 → BigQuery), as views de sessões e leads leem `source`, `medium` e `campaign_name` da sessão (skill `dados-e-metricas`). É lá que o padrão se confere depois de publicado.
- A ferramenta pública de geração de UTM do projeto, se existir, é ampla de propósito; o que é só do projeto fica em [`combinacoes.json`](combinacoes.json).
