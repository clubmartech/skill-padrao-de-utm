# padrao-de-utm

> Skill para agentes de IA (Claude Code, Codex, Antigravity e outros que leem `SKILL.md`) · grupo **Dados e operação**
> Autor: **Dionatha Rodrigues - Club Martech** · licença MIT

Padrão único de UTM para toda comunicação que leva tráfego ao site: origem e mídia que o GA4 reconhece (canal previsto antes de publicar), campanha por ação com padrão de nome, conteúdo pela posição do link, normalização (minúsculas, hífen, sem acento), nunca UTM em link interno, nunca dado pessoal, e registro de cada link por ação.

**Quando usar.** Use para "gera a UTM", "link com UTM", "qual utm_source", "padroniza as UTMs", "UTM da newsletter", "UTM da campanha", "esse link está certo?", "por que caiu em Unassigned", "registro de campanhas".

**Quando não usar.** NÃO use para implementar tag ou evento (`dados-e-metricas`) nem para atribuição e relatório de performance (`dados-e-metricas`).

Funciona para qualquer empresa, nicho, mercado e país: o que é do seu negócio vem da configuração abaixo,
não do texto da skill.

## Como usar

1. Tenha à mão a URL de destino e a lista de peças (e-mail, anúncio, post) da ação.
2. Peça os links dizendo o canal, a campanha e as variações (botão, criativo).
3. Rode a validação nos arquivos da peça e registre os links no registro de campanhas.

## Exemplo

**Pedido ao agente:**

> Gera os links com UTM da newsletter de março, com os três botões do e-mail.

**O que você recebe:**

Tabela com os três links: utm_source=newsletter, utm_medium=email, utm_campaign=2027-03-newsletter-marco, utm_content=botao-topo / botao-meio / rodape; checagem de que nenhum aponta para link interno; linha pronta para o registro de campanhas.

**Script da skill, para conferir instalação e opções** — rode dentro da pasta da skill (`padrao-de-utm/` neste repositório ou `~/.claude/skills/padrao-de-utm/` depois de instalar):

```bash
python3 scripts/utm.py --help
```

## O que vem no repositório

```
SKILL.md
references/
  biblioteca-utm.json
  combinacoes.json
  contexto-do-projeto.md
  interface.md
scripts/
  utm.py
```

## Configuração

## Contexto do projeto

A skill se adapta ao seu negócio, mercado e país pelo arquivo `CONTEXTO-DO-PROJETO.md` na raiz do projeto
(ou o caminho em `CONTEXTO_PROJETO`). O modelo completo vem neste repositório
(`CONTEXTO-DO-PROJETO.modelo.md`); a skill lê só os campos abaixo. Se faltar algum, o agente pergunta só o que
a tarefa precisa e oferece gravar — nunca inventa.

| Campo | O que é / exemplo |
| --- | --- |
| `marca.site` | https://exemplo.com |
| `canais.ativos` | site, blog, e-mail, Instagram, LinkedIn, YouTube, WhatsApp, comunidade, mídia paga… |
| `canais.esp` | ferramenta de e-mail (ex.: Mailchimp, RD Station, Brevo, HubSpot) |
| `dados.analytics` | ex.: GA4, Matomo, Plausible |
| `dados.padrao_utm` | link para o registro de campanhas, se houver |
| `utm.registro_de_campanhas` | ver `references/contexto-do-projeto.md` da skill |
| `utm.dominios_proprios` | ver `references/contexto-do-projeto.md` da skill |
| `utm.gerador` | ver `references/contexto-do-projeto.md` da skill |
| `utm.taxonomia_de_origens` | ver `references/contexto-do-projeto.md` da skill |
| `utm.plataformas_com_custo_importado` | ver `references/contexto-do-projeto.md` da skill |

Detalhes, exemplos e o que acontece sem cada campo: `references/contexto-do-projeto.md` dentro da skill.

### Variáveis de ambiente

| Variável | Obrigatória | Segredo | Para que serve | Como preencher |
| --- | --- | --- | --- | --- |
| `PROJETO_RAIZ` | não | não | Raiz do seu projeto. | padrão: diretório atual Ex.: `~/meu-projeto`. |
| `UTM_DOMINIOS_PROPRIOS` | não | não | domínios próprios, separados por vírgula (links para eles não levam UTM) | padrão: lista em references/combinacoes.json (exemplo.com) Ex.: `exemplo.com,blog.exemplo.com`. |
| `UTM_REGISTRO` | não | não | CSV do registro de campanhas | padrão $PROJETO_RAIZ/registro-de-campanhas.csv Ex.: `~/meu-projeto/registro-de-campanhas.csv`. |

## Requisitos

**Python 3.10+** — os scripts usam só a biblioteca padrão.

## Instalação

```bash
gh repo clone clubmartech/skill-padrao-de-utm
cd skill-padrao-de-utm
./instalar.sh                                  # Claude Code, para você (~/.claude/skills)
./instalar.sh claude --projeto ~/meu-projeto   # só num projeto (recomendado: já prepara o contexto)
```

Outros agentes: `./instalar.sh codex` (`~/.agents/skills`), `./instalar.sh antigravity`
(`~/.antigravity/skills`) ou `./instalar.sh todos`. Qualquer agente que leia `SKILL.md` com frontmatter
`name` + `description` funciona: copie a pasta da skill para onde ele procura skills.

Versão já instalada é guardada ao lado como `.<nome>.antes-<data>`; nada é apagado.

Com `--projeto`, o instalador também cria no projeto o `CONTEXTO-DO-PROJETO.md` (a partir do modelo) e o
`marca.json` (a partir do exemplo), **só se ainda não existirem**. Preencha os dois com os dados do seu negócio.

Em terminal interativo, o `instalar.sh` pergunta cada variável do `.env.example` e grava em
`~/.config/skills/skills.env` (permissão 600); as chaves de API que os scripts sabem ler do Keychain do macOS
podem ir para lá. Para carregar as variáveis em todo terminal:

```bash
echo '[ -f "$HOME/.config/skills/skills.env" ] && source "$HOME/.config/skills/skills.env"' >> ~/.zshrc
```

Prefere à mão? `cp .env.example .env`, preencha e rode `set -a; source .env; set +a` antes dos scripts.

Depois, abra uma sessão nova do agente.

## Como conferir

1. Abra uma sessão nova e peça algo que case com "Quando usar".
2. O agente deve carregar a skill `padrao-de-utm` (no Claude Code, `/skills` lista as instaladas).
3. Rode um script com `--help` para conferir dependências e variáveis antes do uso real.

## Skills relacionadas

Da mesma suíte (cada uma tem repositório próprio e todas estão em [`Skills`](https://github.com/clubmartech/Skills)). Sem elas, esta skill funciona e só não encaminha:

- [`crm-lifecycle`](https://github.com/clubmartech/skill-crm-lifecycle)
- [`dados-e-metricas`](https://github.com/clubmartech/skill-dados-e-metricas)
- [`ferramentas-html`](https://github.com/clubmartech/skill-ferramentas-html)
- [`google-ads-operacao`](https://github.com/clubmartech/skill-google-ads-operacao)
- [`governanca-e-privacidade`](https://github.com/clubmartech/skill-governanca-e-privacidade)
- [`operacoes-marketing`](https://github.com/clubmartech/skill-operacoes-marketing)
- [`roteador-de-skills`](https://github.com/clubmartech/skill-roteador-de-skills)

---

**Autor:** Dionatha Rodrigues - Club Martech · [clubmartech.com.br](https://clubmartech.com.br) · Licença [MIT](LICENSE): use, adapte e redistribua mantendo o aviso de copyright.
