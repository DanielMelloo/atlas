# Ficha de segurança do projeto

Ficha da própria skill `atlas`, feita com o modelo de `atlas/assets/SEGURANCA.md`. Não coloque segredos aqui.

## Projeto

| Campo | Valor |
| --- | --- |
| Nome e repositório | atlas · https://github.com/DanielMelloo/atlas (público) |
| Stack e hospedagem | Markdown e Python 3 só com a biblioteca padrão. Distribuído como pacote `.skill` e pelo GitHub |
| Perfil do atlas | 2 · Produção, porque outras pessoas executam o verificador nos próprios projetos |
| Dono e substituto | DanielMelloo · substituto não definido |
| Última verificação automática | 16/12/2026 · ALTA 0, MÉDIA 0, BAIXA 0 (com `--ignorar "testes/*"`) · gitleaks 8.30.1 sem vazamentos. No CI, o resultado incompleto também falha |
| Última revisão completa | 16/12/2026 · commit desta ficha · relatório abaixo |

## Contexto que define as regras

| Pergunta | Resposta | Consequência |
| --- | --- | --- |
| Cobra ou vende? | Não | PAG e LEG-02 não aplicáveis |
| Emite nota fiscal? | Não | FIS não aplicável |
| Menores de 18 anos podem usar? | Não há cadastro nem coleta de dados | LEG-03 não aplicável |
| Dados sensíveis, documentos ou CPF? | Não guarda dados pessoais. O verificador roda localmente e não envia nada, exceto `npm audit`, que consulta o registro do npm com a lista de dependências | PRIV: só transparência no README |
| Login com Google ou outro provedor? | Não | SES não aplicável |
| Pessoa jurídica com fins econômicos? | Não informado | LEG-01 não aplicável: não há aplicação com usuários |
| Hospedagem ou fornecedores fora do Brasil? | GitHub (EUA), sem dados pessoais de terceiros | PRIV-06 não aplicável |
| IA dentro do produto? | É uma skill lida por IA | IA-02, IA-03 e IA-06 aplicáveis às instruções |

## Suposições feitas sem confirmação

- O repositório é mantido por uma pessoa, sem equipe para revisão em dupla.

## Regras aplicadas

| Área | Regras | Evidência |
| --- | --- | --- |
| Segredos e histórico | INF-02, INF-06, INF-07 | gitleaks 8.30.1 sem vazamentos. `.gitignore` exclui `.env`. Valores fictícios dos testes montados por partes, sem exceções no gitleaks |
| Verificador sem execução de código de terceiros | VAL-03, DEV-03 | pip-audit com `--no-deps --disable-pip`. git com `core.fsmonitor=false` e hooks desligados. Sem `shell=True` |
| Verificador sem leitura fora do projeto | VAL-03 (caminhos) | Links simbólicos ignorados. Teste `test_nao_segue_links_simbolicos` |
| Relatório sem segredos | OPS-01, INF-02 | Mascaramento de valores. Teste `test_segredos_nunca_aparecem_no_relatorio` |
| Achados não podem ser escondidos | ACL-01 (sem exceção implícita) | Pastas `atlas/` e `.atlas/` só são puladas no próprio repositório da skill. Teste `test_pastas_com_nome_do_atlas_nao_escondem_codigo` |
| Cadeia de software | INF-04, INF-05, DEV-02 | Ação de CI fixada por hash, gitleaks pelo SHA-256 do binário oficial, pacotes por versão. CI com `permissions: contents: read` e `persist-credentials: false` |
| Comunicação de falhas | GOV-03 | `SECURITY.md` |
| Integridade da documentação | DEV-02 | CI confere se `atlas/references/atlas/` foi gerado a partir de `docs/` |

## Pendências

| Item | Regra | Risco | Responsável | Prazo |
| --- | --- | --- | --- | --- |
| Proteger a branch `main` (exigir PR e CI verde, bloquear force push) | INF-05 | Alteração direta ou acidental da skill que outras pessoas instalam | Dono | Antes de divulgar |
| Ativar o reporte privado de vulnerabilidades (Settings → Security) | GOV-03 | `SECURITY.md` aponta para um canal desligado | Dono | Antes de divulgar |
| MFA resistente a phishing (passkey ou chave) na conta GitHub | AUT-07 | Conta tomada publica skill adulterada | Dono | Imediato |
| Publicar releases com o pacote e seu hash SHA-256, idealmente com atestado do GitHub | DEV-02 | Quem baixa não consegue conferir a origem do `.skill` | Dono | Próxima versão |
| Rodar os evals com um agente real (`evals/rodar.py`) em ambiente descartável e registrar a média | IA-02, AUD-02 | A skill pode não ser acionada ou ser seguida parcialmente | Dono | Antes de cada release |
| Escolher uma licença | — | Sem licença, ninguém pode legalmente reutilizar o conteúdo | Dono | Antes de divulgar |
| Revisar versões fixadas (checkout, gitleaks, pip-audit) | INF-04 | Versões antigas com falhas | Dono | Trimestral |

## Falsos positivos aceitos da verificação automática

| Achado | Local | Motivo |
| --- | --- | --- |
| BD-02, IA-03, INF-02, SES-03 | `testes/test_verificar.py` | Exemplos vulneráveis de propósito, usados para provar que o verificador os detecta. Ignorados só no CI deste repositório, com `--ignorar "testes/*"` explícito |

## Pontos para advogado ou contador

- Escolha da licença e responsabilidade por orientações legais publicadas. O README já avisa que o material não substitui advogado e contador.
