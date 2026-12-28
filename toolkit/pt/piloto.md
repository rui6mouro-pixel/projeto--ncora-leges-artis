# Implementação num serviço: protocolo de viabilidade proposto

**Estado:** proposta para discussão institucional. Não existe piloto aprovado, parceiro confirmado, amostra recrutada, nem eficácia demonstrada.

## Pergunta de avaliação

É praticável integrar um plano de crise colaborativo, uma revisão após crise e um processo de seguimento explícito num serviço de saúde mental, preservando a escolha e a privacidade da pessoa?

## Etapas

| Fase | Entregável | Condição para avançar |
|---|---|---|
| 1. Preparação | Âmbito, serviço, coordenação, mapa de recursos e legislação local | Responsável institucional identifica autorizações, riscos e recursos necessários |
| 2. Cocriação | Instrumentos revistos com pessoas com experiência vivida, equipa clínica e apoio jurídico | Revisão de linguagem, acessibilidade, consentimento e limites |
| 3. Simulação | Percursos fictícios, responsabilidades e contactos verificados | Corrigir falhas antes de envolver pessoas reais |
| 4. Piloto | Protocolo aprovado; período, elegibilidade e recolha definidos previamente | Obter autorizações aplicáveis; participação voluntária; não alterar acesso aos cuidados |
| 5. Avaliação | Relatório agregado de viabilidade, dificuldades, efeitos indesejáveis e alterações | Revisão independente e decisão fundamentada de continuar, corrigir ou interromper |

Adapta o circuito aos serviços existentes; o Âncora não deve criar um circuito de resposta urgente paralelo. O serviço mantém a responsabilidade pelos cuidados. A equipa deve estabelecer uma via para comunicar problemas e definir previamente quem pode suspender o piloto por risco, violação de privacidade ou sobrecarga.

Antes da fase 4, registar a revisão utilizando a [ficha de revisão independente](revisao-independente.md), incluindo simulações fictícias e resolução de falhas críticas.

## Preparar a medição

1. Definir o universo elegível, período, regra de contagem, fonte interna e data de corte antes da recolha. Distinguir pessoas de episódios de crise.
2. Decidir quais os indicadores aplicáveis. Registar o número de observações elegíveis, positivas, negativas e com informação insuficiente; documentar exclusões separadas.
3. Apresentar os valores brutos e a proporção documentada (positivas/elegíveis). Se houver observações desconhecidas, apresentar essa contagem. Denominador zero significa não calculável.
4. Analisar a experiência das pessoas, recusa de participação, dificuldade de uso, falhas de continuidade, carga de trabalho e efeitos indesejáveis. Não tratar a participação ou recusa como um resultado clínico.
5. Evitar comparações entre serviços ou períodos sem contexto equivalente. Uma melhoria na documentação, por si só, não demonstra melhoria clínica ou redução de crises.

### Classificar cada observação

- Positiva: evidência suficiente de que o critério documental foi cumprido.
- Negativa: evidência suficiente de que o critério documental não foi cumprido, no âmbito e período definidos.
- Desconhecida: não existe informação suficiente para decidir. Uma lacuna documental pode impedir verificar se ocorreu uma ação.
- Não elegível: excluir apenas com uma razão previamente definida e documentada; não confundir com informação em falta.

A soma de positivas, negativas e desconhecidas tem de ser igual ao total elegível. Uma pessoa pode contribuir para indicadores de pessoas e vários episódios para indicadores de episódios; não somar estes denominadores.

O relatório apresenta a proporção positiva documentada e a cobertura de informação (positivas + negativas, divididas pelo total elegível). Apresenta também um intervalo aritmético de possibilidades: se todas as observações desconhecidas fossem negativas, o limite inferior seria positivas/elegíveis; se fossem positivas, o superior seria (positivas + desconhecidas)/elegíveis. Este intervalo não é um intervalo de confiança nem uma estimativa de eficácia.

**Exemplo sintético, sem dados reais:** 10 observações elegíveis, 6 positivas, 2 negativas e 2 desconhecidas. Proporção positiva documentada: 60%; cobertura: 80%; intervalo possível: 60–80%. Não inferir que 40% não receberam cuidados.

[Registo de indicadores](../../registry/indicators.csv) · [Modelo de contagens agregadas](../../registry/pilot-counts-template.csv) · [Auditoria de processos](auditoria.md) · [Adaptação local](adaptacao-local.md)

O ficheiro de contagens é um modelo vazio. Usa uma cópia no ambiente institucional autorizado. Não carregues no GitHub dados reais, mesmo pseudonimizados. Antes de divulgar números agregados, fazer revisão de risco de reidentificação e aplicar regras locais de supressão de células pequenas.

## Validação local das contagens

Na raiz de uma cópia local do repositório, executa o comando com o caminho de uma cópia privada do modelo:

```sh
python3 scripts/pilot-report.py /caminho/privado/contagens.csv --lang pt
```

O programa verifica os identificadores e a soma das contagens, apresenta proporções documentadas, cobertura e limites aritméticos da informação desconhecida; assinala denominadores nulos e linhas por preencher. Não envia dados, não armazena resultados nem aplica supressão de células pequenas. O relatório deve ficar no ambiente autorizado.

## Decisão final

Relatar alcance, recursos, desvios do protocolo, limitações, problemas detetados, contributos das pessoas e alterações propostas. Sem dados próprios, não alegar redução de internamentos, autolesão ou mortalidade. Uma avaliação de viabilidade não substitui um estudo de eficácia.
