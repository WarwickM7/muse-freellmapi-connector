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
Só me peça duas coisas: o host do meu FreeLLMAPI e a chave unificada na
página segura. Nunca peça a chave no chat. Faça todo o resto sozinho e
me prove no fim que funcionou.
```

Voce so faz duas coisas: dizer o **host** do seu FreeLLMAPI (nome MagicDNS,
ex. `minha-maquina.tailXXXX.ts.net`) e colar a **chave unificada** dele na
pagina segura do Muse. O Muse baixa o repo, registra a conexao no cofre,
monta o conector, configura roteamento, prova com `modelos` + teste `auto`
e liga a regra de uso no seu `SOUL.md`. Detalhe do que ele executa:
[INSTALAR.md](INSTALAR.md).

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
