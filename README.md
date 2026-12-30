# Muse + FreeLLMAPI: roteamento nativo C1-C5

Conector que deixa o Muse delegar tarefas simples aos provedores
gratuitos do FreeLLMAPI (API compativel com OpenAI), mantendo decisao,
fiscal, segredo e visual critico no Muse.

## Instalar: cole UM prompt no seu Muse

Nao tem passo a passo manual. Cole isto no seu Muse e ele instala tudo:

```text
Instale o conector FreeLLMAPI deste repositório no meu Muse, de forma
automática, seguindo o INSTALAR.md dele:
https://github.com/WarwickM7/muse-freellmapi-connector
Só me peça três coisas: o host do meu FreeLLMAPI, a chave unificada na
página segura e o meu nível de uso do gratuito (leve, equilibrado ou
máximo). Nunca peça a chave no chat. Faça todo o resto sozinho e
me prove no fim que funcionou.
```

Voce so faz tres coisas: dizer o **host** do seu FreeLLMAPI (nome MagicDNS,
ex. `minha-maquina.tailXXXX.ts.net`), colar a **chave unificada** dele na
pagina segura do Muse e escolher o **nivel de uso** do gratuito (abaixo).
O Muse baixa o repo, registra a conexao no cofre, monta o conector,
configura roteamento e nivel, prova com `modelos` + teste `auto`
e liga a regra de uso no seu `SOUL.md`. Detalhe do que ele executa:
[INSTALAR.md](INSTALAR.md).

## Nivel de uso (voce controla)
Na instalacao o Muse pergunta e grava `nivel_uso` no `config.json` do
conector (trocar depois = editar esse campo, sem reinstalar):
- **leve** — delega so C1; o resto fica no Muse.
- **equilibrado** (padrao) — delega C1-C3 + codigo.
- **maximo** — delega C1-C4 + codigo e **quebra toda tarefa em pedacos**:
  roteiro, titulo, proposta, pin, pesquisa e rascunho vao ao gratuito
  primeiro; Muse decide, confere visual/QA e fecha.
C5, segredo, fiscal, gasto, publicacao e visual critico nunca delegam, em
nenhum nivel. Confira com `freellm.py nivel`; `--nivel-uso` sobrescreve
numa chamada so.

Pre-requisito seu, uma vez: FreeLLMAPI instalado/aberto na sua maquina, com
seus provedores gratuitos cadastrados ([guia](docs/GUIA-PROVEDORES.md)) e
exposto so na sua rede privada em HTTPS (ex.: Tailscale Serve, nunca Funnel).

## Niveis
- **C1** fraco gratuito · **C2** forte gratuito
- **C3** gratuito prepara, Muse decide · **C4** gratuito so pacote/checklist
- **C5** Muse decide; o helper **bloqueia** a delegacao
- `codigo` transversal para script/bug/refatoracao

O comando `auto` classifica a tarefa (heuristica + bloqueio de segredo),
aplica teto diario por equipe/nivel, chama o modelo pinado, grava
`ledger.jsonl` e, se falhar, desce a cadeia de fallbacks (1 tentativa por
modelo, sem repetir 429/502) antes de devolver para o Muse. `--json` e o
formato de saida; para exigir JSON no texto do modelo use `--exigir-json`.

## Seguranca
- Chave so no cofre do Muse: o helper usa surrogate, nunca le a chave real.
  Nada de chave em chat, codigo, config ou variavel de ambiente no Muse.
- Este repo nao traz chave, host nem dado de ninguem: cada pessoa conecta o
  proprio FreeLLMAPI, com os provedores gratuitos dela.
- Sem segredo/fiscal/pessoal/visual critico no gratuito: prompt delegado sai
  para terceiro. `.gitignore` barra `config.json`, `roteamento.json`,
  `ledger.jsonl`, `.env` e chaves.

Licenca MIT.

## Apoie a Tron S.A.

Este conector e gratuito e de codigo aberto. Se ele te ajudou e quiser
contribuir voluntariamente, a chave Pix da Tron S.A. (MEI) e o CNPJ:

**Pix (CNPJ): 69.762.937/0001-09**

Contribuicao voluntaria, sem contrapartida obrigatoria. Obrigado!
