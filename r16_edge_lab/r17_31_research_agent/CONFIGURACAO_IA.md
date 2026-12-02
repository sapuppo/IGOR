# Configuração da IA — R17.32

O pesquisador agora lê `settings.local.json`, sem credenciais. Variáveis de ambiente explícitas têm prioridade. O configurador rejeita chaves no arquivo, URLs com credenciais e HTTP fora de loopback.

## Ollama no computador local

Com Ollama ativo e um modelo já instalado, executar `CONFIGURAR_IA_LOCAL.bat` e escolher um dos modelos detectados. O configurador não instala nem baixa modelos e não escolhe por conta própria um modelo pago. O endpoint local usa `max_tokens`, conforme o contrato de compatibilidade do Ollama.

Depois testar:

```bash
python configure_model.py --check
```

O teste faz uma chamada real ao modelo configurado e valida JSON pelo mesmo adaptador usado na pesquisa. Somente após o teste é apropriado iniciar `INICIAR_PESQUISA.bat`. O processo permanece em primeiro plano; não é um serviço instalado.

## API configurável

Executar `python configure_model.py` e preencher URL completa, modelo e parâmetro de tokens aceito pelo provedor. A chave, quando necessária, deve ficar em `IGOR_LLM_API_KEY` no ambiente local; não deve ser enviada por chat ou salva no repositório. O teste `--check` usa a API configurada e pode consumir tokens do provedor.

## Verificação nesta entrega

42 testes passaram: 36 existentes e 6 novos de configuração, sem chamadas pagas. Nenhum modelo real foi configurado ou testado nesta etapa: faltava a escolha do usuário, não havia credencial de API e o dispositivo registrado estava offline. O BAT não foi executado num Windows nesta sessão. A configuração não habilita operações financeiras.

Documentação oficial consultada: [listagem de modelos](https://docs.ollama.com/api/tags) e [compatibilidade OpenAI](https://docs.ollama.com/api/openai-compatibility).
