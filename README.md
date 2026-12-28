# Projeto Âncora | Anchor Project

**Ciência, cuidados e direitos · Science, care and rights**

Iniciativa de Rui P. Ribeiro, autor de *Fragmentados: Uma Âncora para a Realidade*. O projeto propõe aproximar a evidência clínica e os direitos em saúde mental da prática quotidiana, a começar pela perturbação de personalidade borderline (PPB).

The project aims to bridge evidence, mental health rights and everyday care, starting with borderline personality disorder (BPD).

**Estado / Status:** versão 0.2.2, proposta em desenvolvimento. Sem validação clínica independente, piloto, resultados de eficácia ou certificação. Sem recolha de dados clínicos. Não é serviço de emergência, consulta, instrumento diagnóstico ou parecer jurídico.

## Recursos em português

- [Plano de crise: folha de preparação](toolkit/pt/plano-de-crise.md). Para preparar uma conversa e uma versão privada com a equipa.
- [Revisão após crise](toolkit/pt/revisao-pos-crise.md). Preparar a revisão colaborativa e combinar o seguimento.
- [Implementação num serviço](toolkit/pt/piloto.md). Protocolo de viabilidade proposto.
- [Registo de ações de melhoria](toolkit/pt/registo-acoes.md). Modelo privado para evidência, ação, responsável e reavaliação.
- [Auditoria de processos de cuidados](toolkit/pt/auditoria.md). Lista de verificação, metodologia e indicadores propostos.
- [Direitos em Portugal](toolkit/pt/direitos-portugal.md). Pessoa de confiança, DAV e procurador de cuidados de saúde.
- [Revisão independente](toolkit/pt/revisao-independente.md). Ficha de verificação e simulação sem dados reais.
- [Adaptação a um país ou região](toolkit/pt/adaptacao-local.md). Modelo para colaboração internacional.

## English resources

- [Crisis plan: preparation worksheet](toolkit/en/plano-de-crise.md). Prepare a private, collaborative discussion with a care team.
- [Post-crisis review](toolkit/en/revisao-pos-crise.md). Prepare a collaborative review and agree follow-up.
- [Implementation in a service](toolkit/en/piloto.md). Proposed feasibility protocol.
- [Improvement action register](toolkit/en/registo-acoes.md). Private evidence, action, ownership and reassessment template.
- [Care process review](toolkit/en/auditoria.md). Checklist, methodology and proposed indicators.
- [Rights in Portugal](toolkit/en/direitos-portugal.md). Trusted person, advance directive and healthcare proxy.
- [Independent review](toolkit/en/revisao-independente.md). Review worksheet and fictional simulation.
- [Country or regional adaptation](toolkit/en/adaptacao-local.md). Template for international collaboration.

## Sítio interativo / Interactive site

A interface bilingue inclui a folha imprimível, revisão após crise, informação sobre direitos, verificador interativo dos processos de cuidados, exportação local CSV e recursos para um piloto.

The bilingual interface includes a printable worksheet, post-crisis review, rights information, an interactive care process checklist, local CSV export and resources for a pilot.

Para usar localmente / To run locally:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://localhost:8000/` (Português) or `http://localhost:8000/en/` (English). Não colocar ficheiros privados na pasta servida. / Do not place private files in the served directory. The site also works by opening `index.html` on a local copy. No external scripts, fonts, accounts or tracking are included. GitHub Pages deployment is not assumed to be configured.

## Fundamento / Evidence

- [Registo estruturado de fontes / Structured source register](registry/sources.csv)
- [Registo de indicadores de viabilidade / Feasibility indicator register](registry/indicators.csv)
- [Modelo vazio de contagens / Empty aggregate counts template](registry/pilot-counts-template.csv) e [verificador local / local validator](scripts/pilot-report.py)
- [Modelo vazio de ações / Empty action template](registry/audit-actions-template.csv)
- [Itens de auditoria em formato reutilizável / Machine-readable audit items](registry/audit-items.json)
- [Posição, método e limites / Scope, method and limitations](GOVERNANCE.md)
- [Contribuir / Contribute](CONTRIBUTING.md)
- [Privacidade e segurança / Privacy and security](SECURITY.md)

Origem editorial: *Fragmentados*, Rui P. Ribeiro, 2.ª edição, novembro de 2026, ISBN 979-13-88532-75-7, fragmento Leges Artis (páginas 141 e seguintes). Foram consultadas as páginas 141–180 e ficha técnica do miolo nesta fase. O livro é o ponto de partida, não uma diretriz clínica. A estrutura dissociativa é a hipótese teórica do autor; esta proposta não a apresenta como definição diagnóstica consensual. A seleção de fontes públicas identifica o âmbito efetivamente consultado e as limitações.

The book is the editorial starting point, not a clinical guideline. Structural dissociation is the author's theoretical framework, not a consensus diagnostic definition. The source register records review scope and limitations.

## Desenvolvimento e validação / Development and validation

```sh
python3 scripts/check.py
node scripts/check-audit.cjs
python3 scripts/check-browser.py --require
```

Os testes verificam estrutura, navegação local, correspondência bilingue, consistência das fontes e comportamento JavaScript em DOM simulado. O verificador de navegador requer Chrome/ChromeDriver e testa larguras de ecrã, teclado, exportação CSV, funcionamento sem JavaScript e saída PDF em execução real. A inspeção visual humana, testes com tecnologias de apoio, revisão clínica e jurídica continuam necessários.

A implementação anterior de leitura pública encontra-se em [PHDA-PORTUGAL-/ancora](https://github.com/rui6mouro-pixel/PHDA-PORTUGAL-/tree/main/ancora). Este repositório é a fonte de manutenção do **kit operacional Âncora**, enquanto a leitura editorial existente mantém a sua finalidade original.

The former editorial reading remains separate. This repository is the maintenance source for the operational Anchor toolkit.

## Próximos passos / Next steps

1. Revisão por pessoas com experiência vivida, psicólogos, psiquiatras e juristas.
2. Testes de acessibilidade, tradução e utilidade.
3. Definição ética e metodológica de um piloto, sem dados identificáveis no GitHub.
4. Adaptações locais com verificação da legislação e serviços.

Não publicar informação clínica individualizada nas issues. Em perigo imediato, contactar os serviços de emergência locais; em Portugal e UE, 112. In immediate danger, contact local emergency services; 112 in Portugal and the EU.

Licenciamento: a publicação neste repositório permite consulta. A licença de reutilização dos materiais do projeto está por definir pelo titular; o texto do livro não é republicado. Third-party sources retain their respective rights.
