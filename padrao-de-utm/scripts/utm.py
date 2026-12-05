#!/usr/bin/env python3
"""Gerador e validador de UTM no padrão da skill `padrao-de-utm`.

Comandos:
  gerar    --url URL --canal CANAL --campanha SLUG [--conteudo X] [--termo X]
           [--origem O --midia M] [--registrar --onde "peça"]
  validar  ARQUIVO_OU_PASTA [--interno]   confere links de uma peça (md, html, txt, csv)
  canal    ORIGEM MIDIA                   prevê o canal do GA4
  verificar                               confere combinacoes.json contra a biblioteca

Variáveis de ambiente (todas opcionais):
  PROJETO_RAIZ            raiz do projeto (padrão: diretório atual)
  UTM_REGISTRO            CSV do registro de campanhas (padrão: $PROJETO_RAIZ/registro-de-campanhas.csv)
  UTM_DOMINIOS_PROPRIOS   domínios do próprio site, separados por vírgula (padrão: combinacoes.json)
"""
import argparse, csv, json, os, re, sys, unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

REF = Path(__file__).resolve().parent.parent / "references"
BIB = json.loads((REF / "biblioteca-utm.json").read_text(encoding="utf-8"))
COMB = json.loads((REF / "combinacoes.json").read_text(encoding="utf-8"))
RAIZ = Path(os.environ.get("PROJETO_RAIZ", "."))
REGISTRO = Path(os.environ.get("UTM_REGISTRO", RAIZ / "registro-de-campanhas.csv"))
# Entradas com prefixo \x0c (form feed) vêm assim da planilha oficial do GA4 e NÃO casam com a fonte pura
LISTAS = {k: {s.lower() for s in v} for k, v in BIB["ga4_fontes"].items()}
PAGO = re.compile(r"^(.*cp.*|ppc|retargeting|paid.*)$")


def dominios():
    env = os.environ.get("UTM_DOMINIOS_PROPRIOS")
    lista = [d.strip() for d in env.split(",")] if env else COMB.get("dominios_proprios", [])
    return [d.lower().removeprefix("www.") for d in lista if d]


def normalizar(txt):
    t = unicodedata.normalize("NFD", txt)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower().strip()
    t = re.sub(r"[\s_]+", "-", t)
    t = re.sub(r"[^a-z0-9-]", "", t)
    return re.sub(r"-+", "-", t).strip("-")


def canal_ga4(origem, midia, campanha=""):
    """Aproximação das regras do grupo de canais padrão do GA4 (confira na documentação atual)."""
    s, m = origem.lower(), midia.lower()
    pago = bool(PAGO.match(m))
    if "cross-network" in campanha.lower():
        return "Cross-network"
    if pago and s in LISTAS["search"]: return "Paid Search"
    if pago and s in LISTAS["social"]: return "Paid Social"
    if pago and s in LISTAS["video"]: return "Paid Video"
    if pago and s in LISTAS["shopping"]: return "Paid Shopping"
    if m in ("display", "banner", "expandable", "interstitial", "cpm"): return "Display"
    if pago: return "Paid Other"
    if s in LISTAS["shopping"] or m == "shopping": return "Organic Shopping"
    if s in LISTAS["search"] or m == "organic": return "Organic Search"
    if s in LISTAS["social"] or m in ("social", "social-network", "social-media", "sm"): return "Organic Social"
    if s in LISTAS["video"] or "video" in m: return "Organic Video"
    if re.search(r"e-?mail", s) or re.search(r"e-?mail", m): return "Email"
    if m == "affiliate": return "Affiliates"
    if m in ("referral", "app", "link"): return "Referral"
    if m == "audio": return "Audio"
    if s == "sms" or m == "sms": return "SMS"
    if m.endswith("push") or "mobile" in m or "notification" in m: return "Mobile Push Notifications"
    return "Unassigned"


def par_padrao(canal):
    info = COMB["canais"].get(canal)
    if not info or "pares" not in info:
        sys.exit(f"canal '{canal}' sem UTM ou fora de combinacoes.json: {info.get('sem_utm') if info else 'inexistente'}")
    return next((p for p in info["pares"] if p.get("padrao")), info["pares"][0])


def gerar(a):
    if a.origem and a.midia:
        origem, midia = a.origem.lower(), a.midia.lower()
    else:
        p = par_padrao(a.canal)
        origem, midia = p["origem"], p["midia"]
    conhecidas = {o["origem"]: o["medias"] for o in BIB["origens"]}
    if origem not in conhecidas or midia not in set(conhecidas[origem]) | set(BIB["midias"]):
        sys.exit(f"combinação fora da biblioteca: {origem} + {midia}. Proponha a inclusão em references/biblioteca-utm.json antes de usar.")
    u = urlparse(a.url)
    host = u.netloc.lower().removeprefix("www.")
    if a.interno:
        sys.exit("link interno não leva UTM: meça o clique por evento")
    q = dict(parse_qsl(u.query))
    q.update({"utm_source": origem, "utm_medium": midia, "utm_campaign": normalizar(a.campanha)})
    if a.conteudo:
        q["utm_content"] = normalizar(a.conteudo)
    if a.termo:
        q["utm_term"] = normalizar(a.termo)
    final = urlunparse(u._replace(query=urlencode(q)))
    prev = canal_ga4(origem, midia, q["utm_campaign"])
    print(final)
    print(f"canal previsto no GA4: {prev}", file=sys.stderr)
    if prev in ("Unassigned", "Paid Other"):
        print("AVISO: canal previsto indefinido; troque a mídia ou justifique por escrito.", file=sys.stderr)
    if a.registrar:
        novo = not REGISTRO.exists()
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        with REGISTRO.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if novo:
                w.writerow(["data", "acao", "canal", "origem", "midia", "conteudo", "destino", "url_final", "canal_previsto", "onde"])
            w.writerow([date.today().isoformat(), q["utm_campaign"], a.canal or "", origem, midia,
                        q.get("utm_content", ""), a.url, final, prev, a.onde or ""])
        print(f"registrado em {REGISTRO}", file=sys.stderr)


def validar(a):
    doms, erros, total = dominios(), 0, 0
    alvo = Path(a.alvo)
    arquivos = [alvo] if alvo.is_file() else [p for p in alvo.rglob("*") if p.suffix in (".md", ".html", ".txt", ".csv")]
    for f in arquivos:
        for n, linha in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            for url in re.findall(r"https?://[^\s)\"'<>\]]+", linha):
                u = urlparse(url)
                proprio = u.netloc.lower().removeprefix("www.") in doms
                q = dict(parse_qsl(u.query))
                tem = any(k.startswith("utm_") for k in q)
                if a.interno:
                    if proprio:
                        total += 1
                        if tem:
                            erros += 1
                            print(f"{f}:{n}: UTM em link interno: {url}")
                    continue
                if not proprio:
                    continue
                total += 1
                if not tem:
                    erros += 1
                    print(f"{f}:{n}: link para o site sem UTM: {url}")
                    continue
                for k in ("utm_source", "utm_medium", "utm_campaign"):
                    if k not in q:
                        erros += 1
                        print(f"{f}:{n}: falta {k}: {url}")
                for k, v in q.items():
                    if k.startswith("utm_") and k != "utm_id" and v != normalizar(v):
                        erros += 1
                        print(f"{f}:{n}: {k}='{v}' fora do padrão (esperado '{normalizar(v)}')")
    print(f"{total} link(s) conferido(s), {erros} problema(s)")
    sys.exit(1 if erros else 0)


def verificar(_):
    conhecidas = {o["origem"]: set(o["medias"]) for o in BIB["origens"]}
    erros = 0
    for canal, info in COMB["canais"].items():
        for p in info.get("pares", []):
            o, m = p["origem"], p["midia"]
            if o not in conhecidas or (m not in conhecidas[o] and m not in BIB["midias"]):
                erros += 1
                print(f"{canal}: {o}+{m} não existe na biblioteca")
            prev = canal_ga4(o, m)
            if prev != p["canal_ga4"]:
                erros += 1
                print(f"{canal}: {o}+{m} previsto '{prev}', declarado '{p['canal_ga4']}'")
    print("ok" if not erros else f"{erros} divergência(s)")
    sys.exit(1 if erros else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("gerar")
    g.add_argument("--url", required=True)
    g.add_argument("--canal", default="")
    g.add_argument("--campanha", required=True)
    g.add_argument("--conteudo")
    g.add_argument("--termo")
    g.add_argument("--origem")
    g.add_argument("--midia")
    g.add_argument("--registrar", action="store_true")
    g.add_argument("--onde")
    g.add_argument("--interno", action="store_true", help="o link é interno: recusa gerar UTM")
    g.set_defaults(f=gerar)
    v = sp.add_parser("validar")
    v.add_argument("alvo")
    v.add_argument("--interno", action="store_true", help="página do próprio site: qualquer UTM em link para o próprio domínio é erro")
    v.set_defaults(f=validar)
    c = sp.add_parser("canal")
    c.add_argument("origem")
    c.add_argument("midia")
    c.set_defaults(f=lambda a: print(canal_ga4(a.origem, a.midia)))
    sp.add_parser("verificar").set_defaults(f=verificar)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
