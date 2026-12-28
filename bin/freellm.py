#!/usr/bin/env python3
"""Roteamento nativo Muse -> FreeLLMAPI (API compativel com OpenAI).

Instalacao automatica: ver INSTALAR.md (prompt unico no Muse da pessoa).
No Muse, a chave unificada vive so no cofre: este helper pede um surrogate
a dynamic_credentials e o Muse troca pela chave real so na requisicao
aprovada ao host registrado. Nunca grave a chave em codigo/config/ambiente.

Config (sem segredo), nesta ordem:
  1. variaveis FREELLM_BASE_URL / FREELLM_CONFIG (opcional, sem chave);
  2. config.json ao lado do roteamento.json:
     {"base_url": "https://SEU-HOST:8443/v1", "connector": "custom.freellmapi",
      "nivel_uso": "equilibrado"}
Nivel de uso (a pessoa escolhe na instalacao; FREELLM_NIVEL_USO/--nivel-uso
sobrescreve): leve = delega so C1; equilibrado (padrao) = C1-C3 + codigo;
maximo = C1-C4 + codigo, quebrando toda tarefa em pedacos (texto/roteiro/
titulo/proposta/pin/pesquisa/rascunho no gratuito primeiro). C5 sempre Muse.
  3. padrao local http://127.0.0.1:31415/v1 (so fora do Muse, com
     FREELLM_API_KEY no ambiente local da pessoa; no Muse nao use isso).
Uso:
  freellm.py modelos
  freellm.py nivel                     # nivel de uso vigente e o que delega
  freellm.py classificar --prompt "..."
  freellm.py auto --equipe comercial --prompt "..."   # classifica C1-C5 e delega
  freellm.py chat --equipe produtora --nivel c1 --prompt "..."
Regras: C5 bloqueado (decisao do Muse); sem segredo/fiscal/pessoal;
ledger.jsonl ao lado do config; teto diario por equipe/nivel do config.
"""
import argparse, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CFG_PATH = os.environ.get("FREELLM_CONFIG", os.path.join(RAIZ, "roteamento.json"))
LEDGER = os.path.join(os.path.dirname(os.path.abspath(CFG_PATH)), "ledger.jsonl")

def _config_local():
    for caminho in (os.path.join(RAIZ, "config.json"),
                    os.path.join(os.path.dirname(os.path.abspath(CFG_PATH)), "config.json")):
        try:
            with open(caminho, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            continue
    return {}

_LOCAL = _config_local()
BASE = (os.environ.get("FREELLM_BASE_URL") or _LOCAL.get("base_url")
        or "http://127.0.0.1:31415/v1").rstrip("/")
CONNECTOR = os.environ.get("FREELLM_CONNECTOR") or _LOCAL.get("connector") or "custom.freellmapi"
NIVEIS_USO = {  # nivel escolhido pela pessoa -> niveis C que podem delegar
 "leve": {"c1"},
 "equilibrado": {"c1", "c2", "c3", "codigo"},
 "maximo": {"c1", "c2", "c3", "c4", "codigo"},
}
def nivel_uso(explicito=None):
    bruto = str(explicito or os.environ.get("FREELLM_NIVEL_USO")
                or _LOCAL.get("nivel_uso") or "equilibrado").strip().lower()
    bruto = {"máximo": "maximo", "maximo": "maximo", "max": "maximo"}.get(bruto, bruto)
    if bruto not in NIVEIS_USO:
        raise SystemExit(f"nivel_uso invalido: {bruto!r} (use leve|equilibrado|maximo)")
    return bruto
HOST = urllib.parse.urlparse(BASE).hostname or ""
BLOQUEIO = re.compile(r"(sk-[A-Za-z0-9]{16,}|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b|senha\s*[:=]|api[_ -]?key\s*[:=]|token\s*[:=])", re.I)
ALIASES = {"free/glm-5.3": "glm-5.3", "free/qwen3.8-27b": "qwen3.8-27b",
           "qwen/qwen3.8-27b": "qwen3.8-27b",
           "@cf/meta/llama-3.3-70b-instruct-fp8-fast": "llama-3.3-70b-fp8-fast",
           "@cf/qwen/qwen2.5-coder-32b-instruct": "qwen2.5-coder-32b-instruct"}

# Fallback provado 2026-12-28: primario 429/502/nao-JSON nao repete no mesmo
# modelo; desce a cadeia (1 tentativa/modelo). Ordem = rapido/confiavel no probe.
FALLBACKS = {
 "c1": ["llama-3.3-70b-fp8-fast", "glm-4.7-flash", "gemini-3.5-flash-lite",
        "glm-4.5-flash", "bazaarlink-auto"],
 "c2": ["qwen3.8-27b", "bazaarlink-auto", "llama-3.3-70b-fp8-fast", "glm-5.3"],
 "c3": ["qwen3.8-27b", "llama-3.3-70b-fp8-fast", "bazaarlink-auto"],
 "c4": ["qwen3.8-27b", "llama-3.3-70b-fp8-fast", "bazaarlink-auto"],
 "codigo": ["bazaarlink-auto", "qwen3.8-27b", "llama-3.3-70b-fp8-fast"],
}
def cadeia(primarios, nivel):
    out = []
    for m in list(primarios) + FALLBACKS.get(nivel, []):
        m = ALIASES.get(m, m)
        if m not in out: out.append(m)
    return out
def extrair_json(txt):
    """JSON da resposta (objeto/array, com ou sem cerca ```); erro claro se nao houver."""
    t = txt.strip().strip("`").strip()
    if t.lower().startswith("json"): t = t[4:].strip()
    ini = min([i for i in (t.find("{"), t.find("[")) if i >= 0], default=-1)
    fim = max(t.rfind("}"), t.rfind("]"))
    if ini < 0 or fim <= ini: raise ValueError("resposta sem JSON (sem {..}/[..])")
    return json.loads(t[ini:fim + 1])


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect recusado: confira o host do FreeLLMAPI")

def _opener():
    handlers = [NoRedirect()]
    # Host MagicDNS (.ts.net) so alcanca pelo proxy Tailscale do Muse (3130).
    proxy_env = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or ""
    if HOST.endswith(".ts.net") and proxy_env:
        handlers.append(urllib.request.ProxyHandler(
            {"https": proxy_env.rsplit(":", 1)[0] + ":3130"}))
    return urllib.request.build_opener(*handlers)

def _autenticar(req):
    """Cofre do Muse primeiro (surrogate); ambiente local so fora do Muse."""
    if BASE.startswith("https://") and HOST:
        try:
            sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
            from dynamic_credentials import add_surrogate_to_request
            add_surrogate_to_request(req, CONNECTOR, allowed_hosts=[HOST])
            return
        except Exception:
            if not os.environ.get("FREELLM_API_KEY"):
                raise
    chave = os.environ.get("FREELLM_API_KEY", "")
    if chave:
        req.add_header("Authorization", f"Bearer {chave}")

def chamar(path, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(BASE + path, data=data, method="POST" if data else "GET",
        headers={"Content-Type": "application/json"})
    _autenticar(req)
    try:
        with _opener().open(req, timeout=45) as r:
            corpo = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8", "replace")[:160].replace("\n", " ")
        raise RuntimeError(f"HTTP {e.code} {e.reason}: {corpo}") from e
    try:
        return json.loads(corpo)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"resposta nao-JSON do provedor: {corpo[:120]!r}") from e

def registrar(reg):
    reg = dict(reg); reg["ts"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")

def uso_hoje(equipe, nivel):
    hoje = datetime.date.today().isoformat(); tok = req = 0
    try:
        for linha in open(LEDGER, encoding="utf-8"):
            try: r = json.loads(linha)
            except Exception: continue
            if str(r.get("ts", ""))[:10] == hoje and r.get("equipe") == equipe and r.get("nivel") == nivel and r.get("ok"):
                tok += int(r.get("tokens") or 0); req += 1
    except FileNotFoundError: pass
    return tok, req

def checar_teto(equipe, nivel, cfg):
    no = (cfg.get("equipes", {}).get(equipe, {}) or {}).get(nivel, {}) or {}
    tok, req = uso_hoje(equipe, nivel)
    if no.get("teto_tokens_dia") and tok >= no["teto_tokens_dia"]:
        raise SystemExit(f"TETO tokens/dia {equipe}/{nivel}: {tok}>={no['teto_tokens_dia']}")
    if no.get("teto_req_dia") and req >= no["teto_req_dia"]:
        raise SystemExit(f"TETO req/dia {equipe}/{nivel}: {req}>={no['teto_req_dia']}")

C5 = re.compile(r"(senha|segredo|token|chave|cpf|cnpj|fiscal|publicar|pagar|comprar|apagar|excluir|decida|qa final)", re.I)
C4 = re.compile(r"(checklist|pacote|levantamento completo|auditoria)", re.I)
C3 = re.compile(r"(analise|analisar|comparar|recomendar|estrategia|diagnostico|revisar)", re.I)
COD = re.compile(r"(codigo|script|python|javascript|bug|funcao|refatorar)", re.I)
C2 = re.compile(r"(roteiro|texto longo|reescrever|resumo detalhado|traducao)", re.I)

def classificar(prompt):
    if BLOQUEIO.search(prompt) or C5.search(prompt): return "c5"
    if COD.search(prompt): return "codigo"
    if C4.search(prompt): return "c4"
    if C3.search(prompt): return "c3"
    if C2.search(prompt) or len(prompt) > 1500: return "c2"
    return "c1"

def modelos_de(cfg, equipe, nivel):
    if nivel == "c5": raise SystemExit("C5: decisao Muse, gratuito bloqueado")
    if nivel in ("c3", "c4"):
        return cadeia([m["modelo"] for m in cfg["apoio_claude_exclusivo"][:3]], nivel)
    if nivel == "codigo":
        return cadeia([cfg["codigo_transversal"]["modelo"]], nivel)
    return cadeia([cfg["equipes"][equipe][nivel]["modelo"]], nivel)

def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("modelos")
    nv = sub.add_parser("nivel"); nv.add_argument("--nivel-uso")
    cl = sub.add_parser("classificar"); cl.add_argument("--prompt", required=True); cl.add_argument("--nivel-uso")
    for nome in ("chat", "auto"):
        c = sub.add_parser(nome)
        c.add_argument("--equipe", default="produtora"); c.add_argument("--nivel-uso")
        if nome == "chat": c.add_argument("--nivel", default="c1")
        c.add_argument("--prompt"); c.add_argument("--arquivo"); c.add_argument("--json", action="store_true", help="formato de saida (padrao)"); c.add_argument("--exigir-json", action="store_true", help="resposta do modelo precisa conter JSON valido")
    a = p.parse_args()
    if a.cmd == "modelos":
        d = chamar("/models"); print(json.dumps([m["id"] for m in d.get("data", [])])); return
    uso = nivel_uso(getattr(a, "nivel_uso", None))
    if a.cmd == "nivel":
        print(json.dumps({"nivel_uso": uso, "delega": sorted(NIVEIS_USO[uso]),
                          "quebrar_tarefa": uso == "maximo",
                          "c5": "sempre Muse"}, ensure_ascii=False)); return
    prompt = a.prompt or open(a.arquivo, encoding="utf-8").read()
    if a.cmd == "classificar":
        n = classificar(prompt)
        print(json.dumps({"nivel": n, "nivel_uso": uso,
                          "permitido": n in NIVEIS_USO[uso]})); return
    nivel = classificar(prompt) if a.cmd == "auto" else a.nivel
    if nivel not in NIVEIS_USO[uso]:
        raise SystemExit(f"nivel_uso={uso} nao delega {nivel}: sobe Muse "
                         f"(delega {sorted(NIVEIS_USO[uso])}); quebre a tarefa "
                         "em pedacos cabiveis ou suba o nivel_uso no config")
    if BLOQUEIO.search(prompt):
        raise SystemExit("BLOQUEADO: padrao de segredo/CPF/CNPJ; gratuito nunca recebe segredo/fiscal/pessoal")
    cfg = json.load(open(CFG_PATH, encoding="utf-8"))
    checar_teto(a.equipe, nivel, cfg)
    erros = []
    for tent, mod in enumerate(modelos_de(cfg, a.equipe, nivel)):
        t = time.time()
        try:
            d = chamar("/chat/completions", {"model": mod, "max_tokens": 1200, "temperature": 0.2,
                "messages": [{"role": "user", "content": prompt}]})
            txt = (d["choices"][0]["message"].get("content") or "").strip()
            if len(txt) < 2: raise ValueError("resposta vazia/curta")
            if getattr(a, "exigir_json", False): extrair_json(txt)
            reg = {"equipe": a.equipe, "nivel": nivel, "nivel_uso": uso, "modelo": mod, "servido": d.get("model"),
                   "tokens": (d.get("usage") or {}).get("total_tokens", 0),
                   "latencia_s": round(time.time() - t, 1), "ok": True, "tentativa": tent, "fallback": tent > 0, "erros_anteriores": erros}
            registrar(reg)
            print(json.dumps({"resposta": txt, "registro": reg}, ensure_ascii=False)); return
        except Exception as e:
            erros.append(f"{mod}: {type(e).__name__} {str(e)[:160]}")
    registrar({"equipe": a.equipe, "nivel": nivel, "modelo": None, "tokens": 0, "ok": False, "erros": erros[:4]})
    raise SystemExit("falhou em toda a cadeia de modelos, sobe Muse: " + " | ".join(erros))

if __name__ == "__main__":
    main()
