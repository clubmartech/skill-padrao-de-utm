# Interface — padrao-de-utm

**Quando entra:** Padrão único de UTM para toda comunicação que leva tráfego ao site: origem e mídia que o GA4 reconhece (canal previsto antes de publicar), campanha por ação com padrão de nome, conteúdo pela posição do link, normalização (minúsculas, hífen, sem acento), nunca UTM em link interno, nunca dado pessoal, e registro de cada link por ação. Use para "gera a UTM", "link com UTM", "qual utm_source", "padroniza as UTMs", "UTM da newsletter", "UTM da campanha", "esse link está certo?", "por que caiu em Unassigned", "registro de campanhas". NÃO use para implementar tag ou evento (`dados-e-metricas`) nem para atribuição e relatório de performance (`dados-e-metricas`).

**Recebe:** destino, canal, campanha e posição do link

**Entrega:** URL rastreável e registro de campanha no padrão vigente

**Fronteira:** Aplica o método transferível. Contexto específico vem das referências; uma peça de canal usa a skill de produção do canal, quando houver. Não reabre decisões nem amplia a autorização.

## Componentes de contexto

Os caminhos abaixo são relativos à pasta desta skill (as skills da suíte ficam lado a lado na pasta de skills); se a skill citada não estiver instalada, siga sem ela. Abra somente o componente necessário ao pedido. A instrução atual do usuário e as permissões do ambiente prevalecem sobre estes contratos.

- **Contrato comum** — `../roteador-de-skills/references/interfaces/contrato.md`. Para preservar objetivo, autorização, fontes e passagem de trabalho.
- **Interlocutor** — `../roteador-de-skills/references/interfaces/interlocutor.md`. Ao conversar com o usuário ou distinguir interlocutor de autor da peça.
- **Negócio** — `../roteador-de-skills/references/interfaces/negocio.md`. Quando produto, público, promessa, números ou decisão da empresa importarem.
- **Ambiente e ferramentas** — `../roteador-de-skills/references/interfaces/ambiente.md`. Antes de escolher conector, CLI, configuração ou agendador.
- **Formatos e documentos** — `../roteador-de-skills/references/interfaces/formatos.md`. Ao escolher o artefato, o canal e o executor de documento ou peça.
- **Evidência de mercado e decisão** — `../roteador-de-skills/references/interfaces/mercado.md`. Quando conteúdo, planejamento, análise ou sistema depender de mercado, comportamento, oferta ou delegação de tarefas; dispensar pesquisa em tarefa simples.

## Relações

- **Se a decisão depender de medida ou comparação → dados-e-metricas** (`propria:dados-e-metricas`). Entregue: URL rastreável e registro de campanha no padrão vigente; decisões, fontes, restrições e pendências preservadas. Localização: `../dados-e-metricas/SKILL.md`.
- **Somente se a operação for de Google Ads → google-ads-operacao** (`propria:google-ads-operacao`). Entregue: URL rastreável e registro de campanha no padrão vigente; decisões, fontes, restrições e pendências preservadas. Localização: `../google-ads-operacao/SKILL.md`.

## Passagem e verificação

Passe objetivo, fatos com fonte, decisões já tomadas, artefatos, restrições e pendências. Reutilize o briefing; pergunte somente o que ainda muda materialmente a execução. Encaminhamento não é autorização para delegar a outro agente, publicar, enviar, gastar ou alterar outro sistema.

Conferir origem, período, agregação, qualidade e reprodução; correlação ou atribuição observacional não provam causalidade.

A skill seguinte preserva a distinção entre fato, hipótese, exemplo e proposta. Memória pessoal, voz assinada e fatos do negócio permanecem nas respectivas fontes.
