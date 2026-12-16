<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

## Pagamentos

**Regra de entrega** — A aplicação só libera o pedido quando o servidor confirma o recebimento correspondente, pelo valor e moeda esperados, na conta certa. O retorno do navegador, um comprovante enviado pelo cliente e a geração de um QR Code não comprovam pagamento.

**PAG-01 · Minimize o contato com cartões.** Prefira checkout hospedado ou componentes tokenizados do provedor. Mantenha número completo do cartão e código de segurança fora do servidor da loja, logs, gravações de tela, atendimento e analytics. O PCI DSS proíbe guardar CVV após a autorização, mesmo criptografado. Confirme com o adquirente ou parceiro o escopo aplicável e as evidências exigidas, inclusive com processamento terceirizado.

**PAG-02 · Calcule o pedido no servidor.** Receba referências a itens e quantidades. Confira catálogo, estoque, limites, cupom, frete, impostos e descontos. Registre uma versão do pedido com total, moeda, comprador, organização e conta recebedora. Use centavos inteiros para reais ou decimal exato com arredondamento definido. Não use ponto flutuante binário para dinheiro.

**PAG-03 · Previna cobranças duplicadas.** Crie uma chave de idempotência por operação lógica e vincule-a a conta, pedido e parâmetros. Reutilize a chave nas tentativas da mesma operação, inclusive no provedor quando suportado. Rejeite o uso da mesma chave com dados diferentes. Se a resposta se perder, consulte a operação original antes de iniciar outra cobrança.

**PAG-04 · Aceite apenas avisos de pagamento assinados.** Valide a assinatura com a biblioteca oficial, a chave do ambiente correto e a representação exata definida pelo provedor, preservando o corpo original quando exigido. Confira a validade temporal e o identificador do evento conforme o protocolo. Assinatura ausente, inválida ou vencida exige recusa antes de enfileirar, alterar o pedido ou disparar uma entrega. Registre a recusa sem segredos. Uma assinatura válida ainda exige a confirmação de PAG-05 e os controles de repetição de PAG-06.

**Se o provedor não assinar avisos**, como ocorre em várias integrações Pix que usam apenas mTLS, há duas opções seguras. A primeira é desativar o webhook financeiro e consultar periodicamente a API autenticada do provedor. A segunda é usar o aviso só como gatilho: o servidor descarta o conteúdo recebido, extrai no máximo o identificador, consulta a API autenticada e decide apenas com a resposta dessa consulta. Nesse caso, mantenha o mTLS exigido pelo provedor, use uma URL de recebimento com segredo próprio e limite a frequência de gatilhos para que não virem abuso de consultas. O certificado mútuo protege o canal, mas, sozinho, não torna o conteúdo do aviso confiável. Veja o [exemplo de verificação da Stripe](https://docs.stripe.com/webhooks).

**PAG-05 · Confira o recebimento.** Consulte a API oficial pelo servidor usando a referência vinculada ao pedido. Confira ambiente, conta do estabelecimento, identificador, moeda, valor e estado exigido para a entrega. Em Pix com cobrança identificada, concilie o `txid` com o pedido e registre o `endToEndId` do recebimento. Para cartão, diferencie autorização e captura. Para boleto, aguarde a confirmação de pagamento. Divergências vão para análise, sem liberação automática.

**PAG-06 · Garanta um único efeito.** Registre notificações válidas de forma durável antes de confirmar recebimento ao provedor. Elimine duplicatas pelo identificador estável do evento no escopo do provedor e da conta. Garanta também unicidade por efeito de negócio, como a concessão de acesso por pedido ou por ciclo de assinatura. Eventos diferentes podem comunicar o mesmo pagamento.

**PAG-07 · Proteja a entrega contra falhas.** Na mesma transação, valide o estado atual, registre a mudança e grave a tarefa de entrega em uma fila persistente no banco (*outbox*). O consumidor deve reconhecer tentativas repetidas. Se o serviço externo não garantir idempotência, verifique o resultado anterior antes de reenviar. Registre falhas para reprocessamento controlado.

**PAG-08 · Trate atrasos e reversões.** Defina transições permitidas para pendência, confirmação, expiração, cancelamento, reembolso parcial ou total e contestação. Uma mensagem antiga não pode reativar um pedido já estornado. Pagamentos tardios, duplicados ou sem vínculo exigem conciliação. Um Pix confirmado ainda pode ser devolvido pelo Mecanismo Especial de Devolução (MED) após alegação de fraude, e um cartão capturado pode sofrer contestação (*chargeback*). Monitore esses eventos, revogue o acesso ou crédito ainda não consumido, registre lançamento compensatório e impeça que saldo gerado pelo pagamento revertido seja sacado. Para produtos de alto risco, defina prazo de retenção antes de permitir saque ou transferência. Em assinaturas, vincule a liberação ao ciclo confirmado e defina as regras de carência e cancelamento.

**PAG-09 · Controle saídas de dinheiro.** Exija permissão específica e autenticação recente. Vincule a confirmação a valor, moeda, beneficiário e operação. Se qualquer dado mudar, exija nova confirmação. Limite a soma de reembolsos, inclusive os em andamento, ao valor recebido. Use o meio original para devoluções quando disponível. Aplique limites e aprovação adicional para saques, mudanças de destino e valores elevados.

**PAG-10 · Concilie e monitore.** Compare periodicamente transações do provedor com pedidos, entregas, saldos e estornos locais. Alerte sobre divergências, notificações paradas e picos de tentativas. Se houver carteira ou créditos, mantenha histórico de lançamentos rastreáveis e corrija por lançamentos compensatórios, sem apagar o histórico.

### Exemplo de decisão de entrega

| Situação de um pedido de R$ 100,00 | Decisão do servidor |
| --- | --- |
| O navegador exibiu sucesso e o provedor ainda indica pendência | Manter pendente e agendar nova consulta |
| Houve recebimento de R$ 90,00 ou em outra conta | Reter a entrega e abrir divergência |
| O provedor confirmou R$ 100,00 para o pedido e a conta corretos | Registrar a confirmação e a tarefa de entrega uma vez |
| Chegaram três avisos sobre o mesmo recebimento | Preservar uma única entrega e um único crédito |
| O pagamento foi confirmado após expirar a reserva de estoque | Reconciliar a disponibilidade e aplicar a política de atendimento ou devolução |
| A aplicação reiniciou após confirmar o pagamento e antes da entrega | Retomar a tarefa persistida e verificar se o efeito já ocorreu |
| O Pix entregue foi devolvido por MED ou o cartão foi contestado | Revogar o que ainda não foi consumido, lançar a compensação e bloquear saque do saldo correspondente |

