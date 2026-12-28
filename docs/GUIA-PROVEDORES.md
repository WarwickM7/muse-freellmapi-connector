# Guia de provedores gratuitos (cadastro)

Regra de ouro: **so gratuito comprovado**. Se pedir cartao, deposito ou
assinatura para liberar o "gratis", pare. A chave de cada provedor vai
**somente dentro do FreeLLMAPI** (app local), nunca em codigo, chat ou GitHub.
Cotas mudam sem aviso: confira no painel do provedor antes de contar com elas.

| Provedor | Cadastro | O que libera (tipico) | Uso no roteamento |
|---|---|---|---|
| Google AI Studio | conta Google -> "Get API key" | Gemini/Gemma com cota diaria por modelo | Editora C1, apoio C3 |
| Groq | conta -> API Keys | modelos abertos rapidos, cota diaria | Comercial C1/C2 |
| Cloudflare Workers AI | conta Cloudflare -> Workers AI -> token | Llama/Qwen Coder, cota diaria | Licitacoes C1, codigo |
| Zhipu (GLM) | conta -> API keys | GLM Flash gratuito | Produtora C1 |
| NVIDIA NIM | conta -> API key | modelos abertos hospedados | apoio C3/C4 |
| BazaarLink | conta -> chave, saldo US$ 0 | modelos `:free` (DeepSeek etc.), cota ponderada/dia | Licitacoes C2, apoio |
| Mistral | conta -> API keys | plano gratuito com limites; ja retornou 402/403 em teste | so apos prova real |

## Passo a passo (cada provedor)
1. Crie a conta com um e-mail dedicado ao projeto.
2. Gere a chave de API no painel do provedor.
3. Cole a chave **no FreeLLMAPI** (Configuracoes > Provedores), nao neste repo.
4. No FreeLLMAPI, copie a **chave unificada** e guarde no cofre do Muse
   (pagina segura do conector) ou em variavel de ambiente local.
5. Prove com leitura: `freellm.py modelos` e um `auto` curto.
6. Ajuste `roteamento.json`: modelo pinado por equipe/nivel + tetos diarios.

## Seguranca
- Prompt delegado sai para terceiro: nunca segredo, dado fiscal, dado pessoal
  ou visual critico. O helper bloqueia padrao obvio, a classificacao e sua.
- FreeLLMAPI escuta so local/tailnet (ex.: Tailscale Serve), nunca internet
  publica/Funnel.
- Falhou 2x: a tarefa sobe para o Muse. Nao insista no mesmo modelo.
