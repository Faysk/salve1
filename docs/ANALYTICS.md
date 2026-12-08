# Analytics — refinamento futuro do acervo
## Dados existentes
O ranking conta um voto público voluntário por navegador/ano, sujeito a alteração ou remoção. Não representa todas as escolhas locais, nem uma amostra representativa da população brasileira. O script scripts/export_rankings.py --output ranking-snapshot.json lê somente os agregados da API pública, sem identificadores de usuários. Executar manualmente após o lançamento; não há tarefa automática nem nova coleta nesta versão.
## Viés de exposição
As cinco músicas fixas são vistas com mais frequência. As rotativas das posições aproximadas 6–20 da fonte têm maior frequência de sorteio que as restantes. Contagens brutas não são comparáveis como medida de preferência. A exposição acumulada ao longo de versões também varia.
## Próxima etapa (planejada, não implementada)
- Definir mecanismo de participação explícita, transparente, minimizado e opcional, antes de registrar exposições ou escolhas; atualizar privacidade e avaliar retenção.
- Se autorizado, contar agregados por ano, faixa, versão do algoritmo e grupo de exposição; deduplicar eventos e limitar abuso. Não coletar histórico de áudio, nome ou email para essa finalidade.
- Comparar taxa de escolha entre faixas efetivamente exibidas, amostras mínimas, intervalos de incerteza e efeitos de posição. Distinguir votos de escolhas e exposição; evitar ajustar automaticamente o ranking histórico.
- Manter slots exploratórios, auditar diferenças por década e revisar editorialmente qualquer promoção de música para fixa. Preservar todos os IDs e votos existentes.
## Status
Dados de exposição e análise estatística ainda não existem. Nenhuma telemetria adicional foi habilitada.
## v0.30
A oitava vaga pode priorizar correspondencia documental e titulo compativel nos metadados. Esse criterio tambem altera a exposicao; registrar versao da politica e distinguir a vaga preferencial das demais em qualquer analise futura. Nenhuma telemetria foi habilitada.
