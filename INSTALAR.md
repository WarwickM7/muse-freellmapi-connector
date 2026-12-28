# Instalação automática — instruções para o Muse da pessoa

Este arquivo é para o **Muse** executar, não para a pessoa seguir passo a passo.
A pessoa só faz três coisas manuais: informar o host do FreeLLMAPI dela,
colar a chave unificada dela na página segura do Muse e escolher o nível
de uso do gratuito (leve, equilibrado ou máximo). Todo o resto é automático.

## Prompt único (a pessoa cola isto no Muse dela)

```text
Instale o conector FreeLLMAPI deste repositório no meu Muse, de forma
automática, seguindo o INSTALAR.md dele:
https://github.com/WarwickM7/muse-freellmapi-connector
Só me peça três coisas: o host do meu FreeLLMAPI, a chave unificada na
página segura e o meu nível de uso do gratuito (leve, equilibrado ou
máximo). Nunca peça a chave no chat. Faça todo o resto sozinho e
me prove no fim que funcionou.
```

## O que o Muse faz sozinho, nesta ordem

1. **Baixa o repo** (clone ou download) para uma pasta temporária de trabalho.
   Não copie chave nenhuma: o repo não traz chave, host nem dado de ninguém.
2. **Pergunta o nível de uso** do gratuito, se ela ainda não disse, em uma
   pergunta só com recomendação: **leve** (delega só C1), **equilibrado**
   (padrão recomendado; C1–C3 + código) ou **máximo** (C1–C4 + código,
   quebrando toda tarefa em pedaços: roteiro, título, proposta, pin,
   pesquisa e rascunho no gratuito primeiro). Guarde a escolha para o
   `config.json` e para o `SOUL.md`; trocar depois é editar o campo.
3. **Pergunta só o host** do FreeLLMAPI da pessoa, se ela ainda não disse.
   Aceite nome DNS completo (ex.: `minha-maquina.tailXXXX.ts.net`) com porta
   opcional. Se ela disser localhost/IP/HTTP puro, explique em uma frase que
   o cofre do Muse só entrega a chave para host DNS em HTTPS e peça o nome
   MagicDNS (Tailscale Serve) dela. Não invente host.
4. **Registra a conexão** com `credentials.request_api_access`:
   `provider: "freellmapi"`, `auth_scheme: "api_key"`,
   `placement: "bearer_header"`, `api_hosts: ["<host sem porta>"]`.
   Apresente o link seguro e espere a pessoa colar a chave unificada dela lá.
   Nunca peça a chave no chat, em arquivo ou variável de ambiente.
5. **Monta o conector** depois que a conexão voltar:
   - Rode o scaffold da skill custom-connector-setup para `freellmapi`
     (cria `~/workspace/custom-connectors/custom.freellmapi/` sem apagar nada).
   - Copie `bin/freellm.py` do repo para
     `~/workspace/custom-connectors/custom.freellmapi/bin/freellm.py`.
   - Copie `roteamento.exemplo.json` para
     `~/workspace/custom-connectors/custom.freellmapi/roteamento.json`
     (só se ainda não existir; nunca sobrescreva roteamento da pessoa).
   - Escreva `~/workspace/custom-connectors/custom.freellmapi/config.json`
     com `{"base_url": "https://<host>[:porta]/v1", "connector": "custom.freellmapi", "nivel_uso": "<leve|equilibrado|maximo escolhido>"}`.
     Sem chave nesse arquivo: a chave vive só no cofre. Se já existir
     config, preserve o resto e só atualize `nivel_uso` com a escolha dela.
   - Complete o `CONNECTOR.md` gerado com host, comandos e regras C1–C5
     deste repo, sem segredo.
6. **Prova sem gastar**: rode
   `python3 ~/workspace/custom-connectors/custom.freellmapi/bin/freellm.py modelos`
   e depois um `auto` curto de teste. Liste quantos modelos voltaram e o
   registro (modelo/tokens) do teste. Se der 401/403, confira host registrado
   e placement antes de pedir reconexão; se der erro de conexão, o problema é
   o FreeLLMAPI/Tailscale dela desligado, não a chave.
7. **Liga o uso nativo**: acrescente ao `~/SOUL.md` dela (sem apagar o resto)
   a regra com o nível escolhido, ex.: "Híbrido nativo (nível <escolhido>):
   classificar toda tarefa C1–C5 e quebrar em pedaços; delegar ao
   FreeLLMAPI pelo helper só o que o nível permite (leve C1; equilibrado
   C1–C3+código; máximo C1–C4+código, texto/roteiro/título/proposta/pin/
   pesquisa/rascunho no gratuito primeiro); Muse decide, confere e fecha;
   C5, segredo, fiscal, gasto, publicação e visual crítico ficam no Muse."
   Prove o nível com `freellm.py nivel` e mostre a saída no relatório.
8. **Fecha com relatório curto**: host conectado, nível de uso gravado,
   modelos provados, teste `auto` com tokens, onde ficou o conector e o que continua manual
   (manter o FreeLLMAPI dela aberto e os provedores gratuitos dela cadastrados).

## Limites que não mudam

- Chave só na página segura/cofre. Nunca no chat, código, config ou log.
- Host só dela, em HTTPS, rede privada (Tailscale Serve) — nunca Funnel/público.
- Sem segredo, fiscal, pessoal ou visual crítico no gratuito: prompt delegado
  sai para terceiro.
- C5 o helper bloqueia; decisão continua do Muse.
- Nada de plano pago, cartão ou gasto para "liberar" gratuito.
