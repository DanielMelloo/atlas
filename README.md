# Atlas

Skill que aplica o **Atlas de Cibersegurança 2.1** a qualquer projeto. Ela cobre segurança técnica, LGPD, Marco Civil, Código de Defesa do Consumidor, ECA Digital e nota fiscal, com foco em aplicações feitas com ajuda de IA no Brasil.

Ao criar, alterar, revisar ou publicar uma aplicação, a skill:

- abre ou cria a ficha de segurança do projeto (`docs/SEGURANCA.md`), para não repetir perguntas entre sessões;
- define o perfil do projeto (protótipo, produção, ou dinheiro e dados sensíveis) e aplica o mínimo obrigatório de cada um;
- lê só as partes do atlas que a tarefa toca e usa receitas prontas para Next.js + Supabase, Node/Express, Django/Flask e Firebase/Expo;
- implementa com as proteções embutidas e escreve testes de sucesso, recusa e repetição;
- roda um verificador automático de segredos, SQL montado com texto, CORS, TLS, RLS, regras do Firebase, portas do Docker e dependências;
- relata as regras atendidas, as pendências e os pontos para advogado ou contador.
- ao fim de uma revisão, oferece provar os achados (AUD-03): escreve testes que falham enquanto a falha existe, com checagem de controle e contraprova por uma correção mínima numa cópia, sem tocar em produção nem no seu código.

## Instalação

Gere o pacote com `python3 ferramentas/empacotar.py`, que cria `dist/atlas.skill`, ou baixe-o na página de [Releases](../../releases) quando houver uma versão publicada. Depois adicione o pacote como skill no Claude. Ela é acionada sozinha nos pedidos de desenvolvimento ou com `/atlas`.

## Estrutura

| Caminho | Conteúdo |
| --- | --- |
| `docs/ATLAS_DE_CIBERSEGURANCA.md` | O atlas completo, para leitura humana. **Fonte única:** edite só aqui. |
| `atlas/SKILL.md` | Instruções da skill. |
| `atlas/references/atlas/` | Atlas dividido por assunto, gerado a partir de `docs/`. Não edite à mão. |
| `atlas/references/stacks/` | Receitas por stack. |
| `atlas/scripts/verificar.py` | Verificador automático, só com a biblioteca padrão do Python. |
| `atlas/assets/` | Modelos de ficha, `security.txt`, GitHub Actions e pre-commit. |
| `evals/casos.json` e `evals/rodar.py` | Casos de comportamento da skill e o executor que roda um agente real e pontua o resultado. |
| `testes/` | Testes automáticos do verificador (`python3 -m unittest discover -s testes`). |
| `SECURITY.md` e `docs/SEGURANCA.md` | Como reportar falhas e a ficha de segurança do próprio repositório. |
| `ferramentas/` | Scripts para dividir o atlas e empacotar a skill. |

## Verificador avulso

```bash
python3 atlas/scripts/verificar.py caminho/do/projeto --saida relatorio.md
```

O verificador devolve **APROVADO** (código 0), **REPROVADO** (1, achado ALTA) ou **INCOMPLETO** (3, alguma verificação aplicável não rodou). Com `--aceitar-incompleto`, o incompleto sai com 0 e o relatório continua avisando. Ele analisa Python por AST, reproduz as migrations do Supabase em ordem para saber o estado final de RLS (ou consulta o banco com `--postgres-env`), audita todos os lockfiles do projeto, inclusive em monorepos (npm, pnpm, Yarn 1, Poetry, uv, Pipenv e requirements; outros ecossistemas com osv-scanner), e roda o Semgrep quando instalado. Ele não segue links simbólicos, mascara valores parecidos com segredos e não instala dependências do projeto verificado. Para pastas baixadas de terceiros que não vieram de um clone, use `--sem-ferramentas` ou rode num contêiner descartável, porque gitleaks e npm leem configurações do projeto. O `npm audit` envia a lista de dependências ao registro do npm. Se `gitleaks`, `npm` ou `pip-audit` estiverem instalados, também verifica o histórico do Git e as dependências. Os achados são indícios para revisão: ausência de achados não prova que o projeto é seguro.

## Atualizar o atlas

1. Edite `docs/ATLAS_DE_CIBERSEGURANCA.md`.
2. Rode `python3 ferramentas/empacotar.py`. Ele regenera `atlas/references/atlas/` e o pacote.
3. Rode os evals, por exemplo `python3 evals/rodar.py --agente "claude -p --permission-mode acceptEdits" --repeticoes 3`, num ambiente descartável, e publique um novo release.

O atlas deve ser revisado até **16/12/2027**, porque leis, resoluções e leiautes fiscais mudam.

## Aviso

Este material orienta a implementação e a revisão. Ele não substitui uma avaliação de segurança independente, nem a análise de advogado e contador para o caso concreto, e não certifica conformidade.
