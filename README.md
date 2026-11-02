# claude_tasks

Exemplo em Python dos três jeitos de disparar uma rotina do Claude:

1. **Agendamento**: cron recorrente (ex.: seg a sex às 9h).
2. **Evento do GitHub**: webhook de PR, push ou issue, com a assinatura HMAC conferida.
3. **API**: requisição POST feita pelo seu próprio código.

`scheduler.py` tem uma seção para cada gatilho; `rotina_config.json` mostra como cada rotina é configurada.
