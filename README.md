# Muse + FreeLLMAPI: roteamento nativo C1-C5

Conector que deixa o Muse delegar tarefas simples aos provedores
gratuitos do [FreeLLMAPI](https://github.com/) (API compativel com OpenAI),
mantendo decisao, fiscal, segredo e visual critico no Muse.

## Niveis
- **C1** fraco gratuito · **C2** forte gratuito
- **C3** gratuito prepara, Muse decide · **C4** gratuito so pacote/checklist
- **C5** Muse decide; o helper **bloqueia** a delegacao
- `codigo` transversal para script/bug/refatoracao

O comando `auto` classifica a tarefa (heuristica + bloqueio de segredo),
aplica teto diario por equipe/nivel, chama o modelo pinado, grava
`ledger.jsonl` e, se falhar 2x, devolve para o Muse.

## Instalacao
1. Instale e abra o FreeLLMAPI; cadastre provedores pelo
   [guia](docs/GUIA-PROVEDORES.md) e copie a chave unificada.
2. Exponha so na sua rede privada (ex.: Tailscale Serve HTTPS) ou localhost.
3. Configure o ambiente (nunca grave a chave no repo):
   `FREELLM_BASE_URL`, `FREELLM_API_KEY`, `FREELLM_CONFIG`.
4. Copie `roteamento.exemplo.json` para `roteamento.json` e ajuste modelos/tetos.
5. No Muse, registre um conector customizado apontando para o seu host
   (Bearer, chave no cofre) e use `bin/freellm.py` como helper.
6. Prove: `python3 bin/freellm.py modelos` e
   `python3 bin/freellm.py auto --equipe comercial --prompt "3 ideias de post"`.

## Seguranca
Sem segredo/fiscal/pessoal no gratuito. Chave so no cofre/ambiente.
`.gitignore` barra `roteamento.json`, `ledger.jsonl`, `.env` e chaves.

Licenca MIT.

## Fallback automatico

Se o modelo primario responder 429/502/timeout ou texto invalido, o helper nao
repete no mesmo modelo: desce uma cadeia de fallbacks (1 tentativa por modelo)
e o registro mostra `fallback: true` com os erros anteriores. `--json` e o
formato de saida; para exigir JSON no texto do modelo use `--exigir-json`.

## Passo a passo para outra pessoa usar no Muse dela

1. Baixe/clone este repo. Ele **não** traz chave nenhuma: cada pessoa usa a própria conta.
2. Abra o **FreeLLMAPI dela**, cadastre os provedores gratuitos dela e copie a **chave unificada** de lá.
3. No Muse dela, crie um conector customizado para o host do FreeLLMAPI dela (localhost ou rede privada dela, ex. Tailscale) e cole a chave **só na página segura/cofre do Muse** — nunca no chat, nunca no código, nunca neste repo.
4. Configure `FREELLM_BASE_URL` (host dela) e `FREELLM_API_KEY` (via cofre/ambiente) e copie `roteamento.exemplo.json` para `roteamento.json` ajustando modelos/tetos.
5. Teste: `python3 bin/freellm.py modelos` e depois um `auto` simples. Se listar modelos, o Muse dela já está falando com o FreeLLMAPI dela.
6. Regra de uso: C1–C4 delega ao gratuito; C5, segredo, fiscal, gasto, publicação e visual crítico ficam no Muse.
