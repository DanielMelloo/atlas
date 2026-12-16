# Política de segurança

## Como reportar uma falha

Não abra issue pública para falhas de segurança. Use **Security → Report a vulnerability** neste repositório (reporte privado do GitHub). Informe:

- o arquivo e a versão (commit) afetados;
- como reproduzir, de preferência com um projeto de exemplo fictício;
- o impacto que você observou.

Você recebe confirmação de recebimento em até 5 dias úteis. A correção é publicada com crédito a quem reportou, se a pessoa quiser.

## Escopo

- `atlas/scripts/verificar.py`, que roda em projetos de terceiros: execução de código, leitura de arquivos fora do projeto, segredos exibidos no relatório e achados escondidos.
- Modelos de CI e pre-commit em `atlas/assets/`.
- Orientações do atlas que, se seguidas, deixariam um sistema vulnerável.

Teste apenas em projetos e sistemas seus ou com autorização (LEG-04 do atlas).
