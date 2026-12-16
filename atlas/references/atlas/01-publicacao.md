<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

## Bloqueios de publicação

**Suspenda a publicação se algum item aplicável estiver pendente ou sem evidência.** Uma tela funcionando demonstra apenas o caminho esperado. Confira também o que acontece quando o pedido é recusado, repetido ou interrompido.

- [ ] As rotas protegidas rejeitam acessos sem permissão, inclusive entre usuários da mesma empresa. Arquivos, exportações e tarefas em segundo plano seguem a mesma política.
- [ ] Cadastro, login, recuperação, troca de e-mail e segundo fator foram validados. Sessões revogadas perderam acesso.
- [ ] O banco e o armazenamento têm permissões mínimas. O pacote público não expõe arquivos sensíveis ou credenciais. A varredura do histórico Git está documentada e todo segredo que vazou foi substituído e revogado.
- [ ] Os testes de injeção e adulteração do conteúdo enviado pelo cliente confirmam que entradas indevidas não executam código nem alteram permissões, preços, saldos ou outras contas.
- [ ] O servidor calcula os valores e confirma o pagamento com o provedor. Só aceita avisos de pagamento com assinatura válida ou os usa apenas como gatilho de consulta autenticada ao provedor. Tentativas repetidas, concorrentes ou fora de ordem não duplicam cobrança, entrega, crédito ou estorno.
- [ ] Produção exige HTTPS, origem autorizada, cabeçalhos de segurança e configuração validada. Depuração, contas padrão e atalhos de teste estão desativados. Uma varredura externa confirmou que só as portas previstas estão abertas e que banco, cache e SSH por senha não são alcançáveis pela internet.
- [ ] A equipe revisou as mudanças críticas e os resultados dos testes. Não há falha crítica ou alta aplicável sem correção ou mitigação comprovada. Alertas descartados têm justificativa.
- [ ] Há evidência de restauração de backup, plano de reversão da versão, interruptores de emergência testados, alertas testados e uma pessoa responsável por atender incidentes.
- [ ] O dono recebeu o alerta de teste de login administrativo. A equipe verificou o canal alternativo, a revogação de sessões, a interrupção de conexões ativas e o desbloqueio seguro.
- [ ] A equipe verificou as obrigações aplicáveis de privacidade, consumidor, registros de acesso, nota fiscal e pagamento, e registrou as decisões.

Se um recurso não existe, registre **não aplicável** e o motivo. Se existe e ainda não foi verificado, registre **pendente**. A contratação de um serviço gerenciado exige conferir sua configuração e como a aplicação o utiliza.

## 30 itens de segurança

Use este índice como roteiro de revisão. A terceira coluna aponta para os [testes de aceitação](13-testes.md#testes-de-aceitação). Os itens abaixo descrevem o resultado esperado. Para comprovar que a aplicação atende a cada um, registre a evidência da versão avaliada.

| Item | Resultado esperado | Regras e testes |
| --- | --- | --- |
| 01 · Login | Autenticação mantida e configurada, respostas discretas, proteção contra abuso e sessão renovada após o login. Login com Google validado no servidor pelo `sub` | AUT-01 a AUT-07, SES-02, SES-04, SES-05 · T03, T04, T07, T55 |
| 02 · Chaves de API | Segredos e chamadas privilegiadas só no servidor, sem cópias no código enviado ao navegador | INF-02, INF-06 · T18, T43 |
| 03 · Banco privado | Cada usuário acessa só os próprios dados por padrão, inclusive em consultas diretas, arquivos e exportações | ACL-02, BD-01, BD-04 · T08, T09 |
| 04 · HTTPS | Navegação redirecionada e operações protegidas recusadas em HTTP | INF-03 · T40 |
| 05 · Senhas | Hash adaptativo com sal por senha e parâmetros revisados | AUT-04 · T03 |
| 06 · Formulários | Todos os dados validados no servidor antes de qualquer efeito | WEB-01, VAL-01 a VAL-05 · T11 |
| 07 · Comentários | Marcação não autorizada e scripts impedidos também na prévia e no painel administrativo | WEB-02 · T10, T41 |
| 08 · Login suspeito | Bloqueio da tentativa ou sessão de risco, registro e aviso imediato ao dono e ao titular | MON-01 a MON-08 · T23, T25, T26, T42 |
| 09 · Administração | MFA resistente a phishing e permissão específica obrigatórios nas telas e nas operações de servidor | AUT-07, ACL-04 · T04, T08, T51 |
| 10 · Limites de tentativas | Limites compartilhados entre servidores, espera progressiva e desbloqueio seguro | AUT-05, MON-07 · T04, T25 |
| 11 · CORS | Somente a origem exata de produção quando necessário, sem curingas | WEB-03 · T40 |
| 12 · Cabeçalhos | Políticas de segurança efetivas nas respostas entregues ao navegador | WEB-04, INF-03 · T12, T40 |
| 13 · Cookies | Sessão com `Secure`, `HttpOnly`, `SameSite`, prazo e revogação | SES-01, SES-02 · T07 |
| 14 · Pedido forjado | Operações autenticadas por cookie recusadas sem validação de CSRF | WEB-03 · T12 |
| 15 · Recuperação de senha | Link de prazo curto, uso único e invalidação após a troca | REC-01 a REC-03 · T05 |
| 16 · Upload | Conteúdo, tipo, tamanho e quantidade verificados antes de liberar o arquivo. SVG e HTML não executam no domínio da aplicação | WEB-05 · T13, T49 |
| 17 · Preço | Se houver cobrança, total calculado pelo servidor e confirmado com o provedor | PAG-02, PAG-05 · T11, T14, T15 |
| 18 · Avisos de pagamento | Somente avisos assinados aceitos. Aviso sem assinatura serve só como gatilho para consulta autenticada, sem usar seu conteúdo | PAG-04 a PAG-06 · T15, T46 |
| 19 · Debug | Depuração e simuladores desativados em produção | INF-01, WEB-04 · T18, T43 |
| 20 · Variáveis de ambiente | Ausência ou valor inseguro impede a inicialização sem revelar segredos | INF-01, INF-02 · T43 |
| 21 · Dependências com falhas | Componentes afetados atualizados e versões corrigidas conferidas | DEV-01, INF-04 · T33, T45 |
| 22 · Pacotes sem uso | Remoção validada por instalação limpa, compilação e testes | INF-04 · T45 |
| 23 · Arquivos expostos | `.env`, chaves, cópias e arquivos internos fora do conteúdo público | INF-06 · T43 |
| 24 · Histórico Git | Varredura histórica documentada, credenciais expostas substituídas e antigas revogadas | INF-07, CRI-02 · T31, T44 |
| 25 · Revisão completa | Código, banco, integrações, infraestrutura e operação avaliados com limites explícitos | AUD-01 · T47 |
| 26 · Simulação e correção | Cenários adversos simulados em ambiente autorizado, correções testadas novamente e relatório com evidências | AUD-02, AUD-03, LEG-04 · T47 |
| 27 · Portas e servidor | Só portas públicas previstas abertas. SSH sem senha e sem `root`. Banco, cache e busca fora da internet | CLD-03, BD-01 · T48 |
| 28 · Pacotes e scripts de terceiros | Pacotes sugeridos pela IA conferidos, scripts de instalação controlados e scripts externos com integridade | IA-02, INF-04, WEB-04 · T01, T45, T49 |
| 29 · Interruptores e reversões | Funções de risco desligáveis sem nova versão. Estornos, MED e contestações revertem o benefício | OPS-05, PAG-08 · T52, T53 |
| 30 · Obrigações legais e fiscais | LGPD, cookies, registros de acesso, comércio eletrônico e nota fiscal tratados conforme o caso | PRIV-01 a PRIV-06, LEG-01 a LEG-04, FIS-01 a FIS-02 · T20, T21, T54, T56 |

[Ver o modelo de relatório](14-revisao-relatorio.md#modelo-de-relatório-de-segurança) · [Voltar ao início](00-inicio.md#atlas-de-cibersegurança-para-aplicações-e-servidores)

