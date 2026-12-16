<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

## Revisão de segurança e relatório

**AUD-01 · Revise o sistema inteiro dentro do escopo autorizado.** Identifique versão, arquitetura, ambientes, integrações, responsáveis, dados críticos e limites de acesso. Compare os [30 itens de segurança](01-publicacao.md#30-itens-de-segurança) com a implementação e examine as demais regras aplicáveis. Inclua código, configurações reais, controles de acesso, banco, infraestrutura, dependências, histórico Git, pagamentos, monitoramento e recuperação. Para cada área, indique o que foi avaliado e o que ficou de fora.

**AUD-02 · Simule falhas, corrija e comprove.** Em ambiente isolado e autorizado, use perfis de teste, dados fictícios e simuladores de integrações para testar o comportamento diante de ações indevidas e falhas. Compare o fluxo permitido com o recusado. Confirme os efeitos sobre dados, sessões, alertas e pagamentos. Se um controle falhar, registre o impacto, corrija a causa, adicione um teste de regressão, repita o caso e valide que o uso legítimo continua funcionando. Antes de uma publicação de alto risco, planeje também uma avaliação independente por profissionais autorizados.

**AUD-03 · Prove cada achado antes de pedir a correção.** Um achado só vira **comprovado** quando há prova reproduzível; sem ela, é **suspeito**. Prove em cópia local ou homologação, com dados fictícios e simuladores dos provedores, nunca contra produção nem com credenciais encontradas na revisão (LEG-04). Escreva o teste afirmando o comportamento seguro, para que ele falhe enquanto a falha existir e passe depois da correção. Inclua uma checagem de controle que passe hoje, como o limite funcionando com o mesmo IP, para mostrar que o teste falha pelo motivo certo e não por preparação errada. Faça a contraprova: aplique uma correção mínima numa cópia temporária, confirme que o teste passa e que a suíte do projeto continua passando, e desfaça a cópia. Quando a falha é de configuração, versão ou arquivo exposto, a prova é a evidência objetiva: caminho, versão instalada, aviso de vulnerabilidade ou hash, nunca o valor de um segredo. Classifique cada achado como **comprovado por teste**, **comprovado por evidência**, **não reproduzido**, que deve ser rebaixado ou descartado no relatório, ou **não testável aqui**, que continua suspeito e registra o que falta para provar. Não altere o código do projeto sem autorização: entregue o teste e a correção mínima como arquivos separados.

### Modelo de relatório de segurança

Entregue um resumo para o responsável pelo produto e mantenha as evidências técnicas sob acesso restrito. Evite dados pessoais, credenciais, corpos de requisição e detalhes sensíveis desnecessários. Anexe o [registro da versão](#registro-da-versão).

| Parte | O que registrar |
| --- | --- |
| Conclusão | Decisão de publicar ou bloquear, riscos principais e justificativa |
| Escopo e limites | Data, versão ou commit, ambiente, componentes revisados, cobertura do histórico Git e áreas não verificadas |
| Método | Testes e revisões executados, ferramentas, versões e evidências com dados ocultados |
| Resultado | Totais por gravidade e situação, com separação entre problemas confirmados, corrigidos, pendentes e alertas descartados |
| Próximas ações | Riscos restantes, medidas temporárias, responsáveis, prazos e data da nova revisão |

Para cada problema confirmado, complete uma ficha como esta.

| Campo | Exemplo fictício de preenchimento |
| --- | --- |
| Identificador e referências | Achado 01 · PAG-04 · T15 e T46 |
| Problema e impacto | Em homologação, o sistema criou uma tarefa financeira para uma notificação sem assinatura. Isso pode gerar processamento indevido |
| Gravidade e motivo | Alta, pois um dado sem autenticação alcançou a fila financeira |
| Prova (AUD-03) | Comprovado por teste. O teste de regressão falha hoje, a checagem de controle passa e a contraprova com a correção mínima ficou verde |
| Evidência anterior | Resultado de teste com dados sintéticos e contagem de tarefas antes e depois |
| Correção aplicada | A validação obrigatória da assinatura passou a ocorrer antes da gravação na fila |
| Evidência após correção | Aviso inválido gera zero tarefas. Aviso válido confirmado produz uma única entrega mesmo se repetido |
| Situação | Correção confirmada em homologação. Verificação da configuração de produção pendente |

**Critério de encerramento** — Marque um achado como corrigido apenas depois de confirmar a correção com nova verificação. Se o teste ainda não foi repetido, indique “correção aplicada, verificação pendente”. Registre limitações de cobertura mesmo quando não houver achados.

## Registro da versão

Copie este quadro para cada revisão. Anexe evidências com acesso restrito e sem segredos. Marque cada regra como **verificada**, **pendente**, **falhou** ou **não aplicável**. Um teste planejado continua pendente até ser executado.

| Campo | Preencher na revisão |
| --- | --- |
| Versão, ambiente, data e revisor | |
| Fluxos alterados e regras aplicáveis | |
| Casos executados, resultados e links das evidências | |
| Itens não aplicáveis e respectivas justificativas | |
| Pendências, riscos, responsáveis e prazos | |
| Dono, substituto, canais de alerta e último teste de entrega | |
| Limites de abuso, prazos de sessão e procedimento de desbloqueio | |
| Evidência de restauração, plano de reversão e teste dos interruptores | |
| Obrigações legais e fiscais verificadas e responsável | |
| Decisão de publicação, motivo e responsável | |

