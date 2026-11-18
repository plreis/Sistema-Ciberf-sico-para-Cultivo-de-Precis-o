# Etapa IV — Plano de negócios inicial do SCCP

**Sistema Ciberfísico para Cultivo de Precisão**  
Oficina de Integração 2 — UTFPR — Professor Wagner Endo  
Equipe: Pedro, Vitor e Marcos — 17/11/2026

## 1. Modelagem do negócio

Propõe-se uma solução modular de monitoramento e automação de pequenas unidades de cultivo protegido. O planejamento adota o Lean Canvas como apoio inicial, por explicitar hipóteses de problema, segmento, solução e métricas. O Business Model Canvas será útil na consolidação das atividades, recursos e parceiros. O material `02_models.pdf`, do professor Wagner Endo, apresenta os dois quadros nas páginas 2–4. O Canvas orienta a análise abaixo e o documento textual desenvolve o plano de negócios.

| Bloco Lean Canvas | Hipótese inicial para o SCCP | Como verificar |
|---|---|---|
| Problema | Dificuldade de acompanhar o substrato e operar irrigação, exaustão e luz com registros consistentes | Entrevista e observação de rotina |
| Segmento | Pequenos produtores de cultivo protegido e viveiros; uso educacional como segmento inicial de ensaio | Entrevistar perfis separados e comparar necessidades |
| Valor | Controle local configurável e histórico de uma zona com expansão modular | Demonstração e avaliação de uso |
| Solução | Sensores, controlador, atuadores e SCADA local | Protótipo integrado e ensaios |
| Canais | Demonstrações, contatos com produtores e instituições de ensino | Registrar origem e conversão dos contatos |
| Receita | Venda do módulo e serviços opcionais de instalação, calibração e manutenção | Levantar disposição a pagar |
| Custos | Componentes, montagem, testes, instalação, suporte e reposição | Cotações e horas registradas |
| Métricas | Instalação concluída, disponibilidade observada, intervenções e satisfação | Medir durante piloto |
| Vantagem defensável | Ainda não demonstrada; integração documentada e experiência de campo são capacidades a desenvolver | Comparação e retorno dos pilotos |

## 2. Resumo

O SCCP busca integrar leitura de substrato e temperatura ao controle de irrigação, exaustão e iluminação. O protótipo utiliza ESP32 com ESP-IDF/FreeRTOS e prevê supervisão local por Modbus TCP e SCADA-LTS. O estágio atual é de desenvolvimento de bancada, com validação elétrica, calibração e integração ainda necessárias. A hipótese comercial é oferecer instalação modular e operação rastreável para unidades pequenas. A viabilidade depende de testes técnicos, compreensão das necessidades do usuário e apuração de custos.

## 3. Descrição do modelo de negócio

A unidade de oferta proposta é um módulo por zona de cultivo, com controlador, instrumentação e interfaces de atuação compatíveis com as cargas escolhidas. O notebook poderá atender uma instalação inicial, enquanto o fornecimento de computador dedicado será avaliado separadamente. O cliente poderá contratar implantação, configuração e manutenção, caso essas atividades demonstrem demanda e sustentabilidade.

O escopo comercial deverá explicitar quantas zonas, sensores e saídas estão incluídos, quais cargas são compatíveis, as condições de instalação e as responsabilidades de operação. Serviços remotos e armazenamento em nuvem dependem de avaliação posterior. O primeiro piloto deve concentrar-se no controle local e no registro de eventos.

## 4. Análise do público-alvo

O segmento primário proposto é o responsável por pequena unidade de cultivo protegido que precisa acompanhar e operar poucos setores. Viveiros e ambientes didáticos constituem segmentos a investigar separadamente. O usuário operacional pode ser diferente do comprador, exigindo entrevistas com ambos.

A pesquisa deverá levantar frequência de irrigação, diversidade de plantas, condições elétricas e hidráulicas, disponibilidade de rede, orçamento, habilidade técnica e consequência de uma falha. Também deverá identificar como o usuário percebe uma leitura inválida, quais comandos precisa executar e quem realiza manutenção. A seleção do primeiro segmento será feita depois dessa coleta. Não há pesquisa com clientes ou disposição a pagar comprovada nesta versão.

## 5. Análise de mercado e concorrência

A comparação inicial considera categorias de solução e exemplos documentados. Não foram levantados tamanho de mercado, participação ou preços comparáveis.

| Alternativa | Oferta observável ou característica | Pergunta para posicionar o SCCP |
|---|---|---|
| Manejo manual e temporizadores | Rotina definida pelo operador ou programação de tempo | O histórico e a resposta ao sensor justificam a complexidade adicional? |
| Integração própria com microcontrolador | Flexibilidade de montagem, com esforço de configuração e manutenção | O pacote documentado reduz trabalho de instalação e suporte? |
| Priva | Portfólio de automação de clima e água para horticultura | Qual necessidade de pequena instalação permanece sem atendimento adequado? |
| Netafim GrowSphere | Controladores e plataforma para planejar, acompanhar e executar irrigação | Quais funções o usuário precisa e qual custo total aceita? |

Os exemplos comerciais comprovam a existência de soluções nessa categoria. A comparação de capacidade, preço e adequação ao porte ainda deverá utilizar propostas equivalentes, incluindo instalação e manutenção. [Priva](https://www.priva.com/horticulture), [Netafim GrowSphere](https://www.netafim.com/en/digital-farming/controllers).

O posicionamento pretendido é modularidade, operação local e transparência dos registros. Economia de água, produtividade e retorno financeiro exigem comparação experimental antes de compor promessa comercial.

## 6. Metas e objetivos

O objetivo técnico inicial é demonstrar uma zona com aquisição válida, comando protegido, exaustão com histerese, iluminação por fotoperíodo e supervisão com histórico. O objetivo de produto é verificar se um operador compreende o estado do sistema, configura parâmetros e reage aos alarmes sem depender continuamente do desenvolvedor.

As metas de validação são concluir o inventário, caracterizar a sonda e a bomba, demonstrar falhas relevantes e registrar uma sessão integrada. Metas numéricas de desempenho serão aprovadas após o levantamento das cargas e das condições de ensaio. A meta comercial inicial é reunir evidência suficiente para decidir se o segmento e a proposta de valor justificam um piloto externo.

## 7. Plano operacional

O processo proposto inclui levantamento do local, seleção de componentes, montagem, inspeção elétrica, configuração, calibração, teste integrado, treinamento e acompanhamento. Cada unidade deverá ter identificação, versão de firmware, configuração exportável e registro dos testes executados.

Pedro coordenará inicialmente hardware, arquitetura e integração; Vitor concentrará firmware e controle; Marcos concentrará comunicação e supervisão. Essa distribuição será confirmada pelos integrantes. A revisão acadêmica e a apresentação serão compartilhadas.

A manutenção deverá prever limpeza e inspeção da sonda, verificação de conexões, ensaio da bomba, cópia do histórico e restauração de configurações. Falhas repetidas e substituições serão registradas para estimar custo de suporte. A liberação de carga física dependerá da validação elétrica correspondente.

## 8. Plano financeiro

Não há base suficiente para apresentar preço, margem ou investimento total. O orçamento será construído a partir de cotações identificadas por data, fornecedor, quantidade e especificação. Componentes já disponíveis serão distinguidos entre custo de aquisição do protótipo e custo de reposição para uma unidade comercial.

| Grupo | Itens a levantar | Base de cálculo |
|---|---|---|
| Instrumentação e controle | ESP32, sonda, DS18B20, cabos e conectores | Quantidade × preço cotado |
| Atuação e proteção | Bomba, driver, relés, fontes e proteções | Especificações elétricas validadas |
| Mecânica e hidráulica | Caixa, reservatório, tubos e fixações | Lista de materiais |
| Montagem e ensaio | Montagem, calibração, teste e documentação | Horas registradas × custo/hora |
| Instalação e suporte | Deslocamento, treinamento e atendimento | Escopo contratado e histórico de horas |
| Operação | Energia, manutenção, reposição e eventual hospedagem | Consumo medido e contratos |

O custo variável por módulo será a soma dos materiais, mão de obra direta, embalagem e demais despesas variáveis. A margem de contribuição unitária será preço líquido menos custo variável. O ponto de equilíbrio em unidades será custo fixo do período dividido pela margem de contribuição, quando esta for positiva. Tributos e encargos deverão ser estimados conforme o regime aplicável antes da comercialização.

A análise de sensibilidade deverá variar custo de componentes, horas de instalação, necessidade de manutenção e quantidade de unidades. O financiamento do protótipo e a política de compra da equipe permanecem decisões a confirmar.

## 9. Relação com o usuário

A interface deverá mostrar medidas, qualidade, modo e estado dos atuadores em linguagem compreensível. O comando manual deverá indicar limites e duração. O treinamento incluirá calibração, reposição de água, limpeza, interpretação dos alarmes e recuperação após falta de energia.

O atendimento proposto terá registro de problema, versão e resposta adotada. Os dados serão exportáveis para reduzir dependência da instalação. Caso se adote acesso remoto, deverão ser definidos autorização, perfis de acesso, retenção e proteção dos dados antes do uso com terceiros.

## 10. Parcerias e colaborações

São possíveis parceiros de validação instituições de ensino, viveiros, pequenos produtores e profissionais de agronomia. Fornecedores de sensores e módulos de potência poderão apoiar especificação e reposição. A possibilidade de colaboração não representa acordo firmado.

A colaboração acadêmica com a disciplina orienta escopo e avaliação. Qualquer piloto externo deverá ter objetivos, responsabilidades e condições de interrupção acordados, especialmente quando houver risco para plantas, equipamentos ou instalação.

## 11. Cronograma

O planejamento usa marcos dependentes, pois o prazo da Etapa IV e a data da apresentação final ainda precisam ser confirmados.

| Ordem | Marco | Dependência | Responsável proposto | Resultado |
|---|---|---|---|---|
| 1 | Recuperar Etapa III e conferir I/II | Revisão da equipe e situação Moodle | Pedro, com revisão de Vitor e Marcos | Documentos e comprovantes organizados |
| 2 | Revisar este plano inicial | Retorno dos integrantes e prazo IV | Equipe | Plano textual aprovado |
| 3 | Fechar inventário e interfaces | Inspeção dos componentes | Pedro | Lista e mapa elétrico |
| 4 | Validar aquisição e controle | Hardware liberado e referências verificadas | Vitor e Pedro | Ensaios reproduzíveis |
| 5 | Demonstrar supervisório | Contrato Modbus e servidor de teste | Marcos | Tags, alarmes e histórico |
| 6 | Integrar e apresentar | Ensaios anteriores aprovados | Equipe | Demonstração e relatório final |
| 7 | Avaliar piloto de produto | Protótipo validado e entrevistas | Equipe | Decisão de continuidade |

A Etapa III venceu em 12/11/2026 segundo a informação atual do grupo. A regularização deve ocorrer antes da expansão funcional. A data de cada marco será fechada a partir do calendário confirmado com o professor.

## 12. Referências

- ENDO, Wagner. *Model Canva*. Material da disciplina, arquivo `02_models.pdf`, páginas 2–4. Consultado localmente em 17/11/2026.
- ENDO, Wagner. *Oficina de Integração 2*. Captura do Moodle e diretrizes da disciplina, pasta acadêmica local.
- Equipe SCCP. *Proposta de projeto — Etapa I*. Fontes e PDF de 15/10/2026. Utilizado como contexto histórico, atualizado pelas decisões de escopo desta execução.
- PRIVA. [Greenhouse technology and horticulture automation](https://www.priva.com/horticulture). Consulta em 17/11/2026.
- NETAFIM. [GrowSphere Controllers](https://www.netafim.com/en/digital-farming/controllers). Consulta em 17/11/2026.
