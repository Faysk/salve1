# Afazeres — Salve 1
## P1 — Cards: mais imagem, menos espaço vazio
Solicitação do proprietário (08/12/2026). No card de Pé De Manacá, o espaço entre título, artista e ações está grande em relação à miniatura.
- Aproximar título e artista, diminuir margens e alturas reservadas desnecessárias; preservar leitura de títulos e nomes longos.
- Reinvestir a altura recuperada em uma área de imagem maior, com enquadramento adequado ao conteúdo. Não cortar capas ou rostos indiscriminadamente; usar fallback editorial onde necessário.
- Manter botões de prévia e escolha e links externos acessíveis, sem aumentar a altura total dos cards nem a área do cabeçalho.
- Validar as 77 rodadas em 320, 390, 1280, 1440 e 1920 px, com e sem escolha; manter as 10 opções inteiramente visíveis no desktop nos tamanhos já validados. Revisar visualmente o exemplo de 1950 e títulos longos.
- Estado: pendente. Prioridade: próxima etapa de refinamento visual.

## P1 — Navegação sem scroll desnecessário
Solicitação do proprietário (08/12/2026), a partir das capturas das seções Privacidade e mídia e Sobre o ano.
- Separar Privacidade e mídia em uma tela dedicada, acessível pelo rodapé ou navegação, com explicações detalhadas e organizadas por assunto. Manter as informações existentes e verificar se estão atualizadas. Não esconder informações essenciais.
- Transformar Sobre o ano e as fontes em uma aba da mesma página, ao lado de Jogar. Exibir contexto, retrato anual, marcos culturais, linha do tempo e referências nessa aba; mover configurações de imagens para um controle compacto adequado.
- Ao alternar abas ou retornar da privacidade, preservar ano, escolhas e progresso. Fechar a prévia quando sair da aba de jogo.
- Priorizar uma tela de jogo compacta, sem scroll vertical no desktop nos tamanhos já validados. Em telas pequenas, permitir scroll necessário ao conteúdo em vez de cortar informações ou reduzir a legibilidade. Privacidade e Sobre podem ter rolagem própria se necessário.
- Testar navegação por teclado, foco, retorno, links diretos e responsividade; confirmar ausência de overflow horizontal.
- Estado: pendente. Prioridade alta, junto ao refinamento dos cards.

## P1 — Prévia sequencial automática
- Após o evento real de conclusão da prévia (YouTube ENDED), avançar automaticamente para a próxima música disponível do mesmo ano, na ordem dos cards.
- Exibir opção clara para ativar/desativar avanço automático, ligado por padrão após o jogador iniciar uma prévia. Nunca iniciar áudio ao carregar a página.
- Manter somente um player ativo; pular faixas sem vídeo cadastrado. Ao terminar a última música, encerrar a sequência sem trocar de ano automaticamente.
- Fechar/parar, mudar de ano ou de aba deve cancelar a sequência. Evitar callbacks atrasados e respeitar bloqueios de autoplay do navegador e restrições do YouTube. Erros de reprodução devem mostrar opção de avançar manualmente; não simular conclusão.
- Testar conclusão, troca de faixa, última faixa, faixas indisponíveis, desativação, cancelamento e erros; preservar escolhas e votos.
- Estado: pendente. Prioridade alta.

## P1 — Player incorporado ao card (substitui o player flutuante)
Solicitação do proprietário (08/12/2026): a própria área de imagem do card ativo deve exibir a prévia, sem popup ou player sobre a página.
- Manter miniaturas nos demais cards; restaurar a miniatura ao parar ou trocar de música. Destacar o card ativo e manter visível o botão de salvar.
- Controles anterior, próximo, parar/repetir e avanço automático, integrados à rodada sem aumentar desnecessariamente a altura dos cards. Avançar/voltar apenas entre faixas disponíveis do mesmo ano; sequência encerra na última.
- Manter um único iframe oficial ativo e visível, respeitando os requisitos de tamanho e controles do YouTube. Se a área compacta não comportar o mínimo exigido, adaptar o layout responsivo do card ativo, sem ocultar controles ou recortar o iframe.
- Preservar foco, escolha, navegação e modo de imagem leve; cancelar reprodução ao mudar de ano/aba ou parar. Avançar por evento de conclusão, nunca iniciar áudio sem ação inicial do jogador.
- Validar especialmente a altura da grade, visibilidade das dez músicas no desktop, mobile, navegação manual, sequência automática e falhas do provedor. A solução substitui o dock flutuante atual; não criar outro popup.
- Estado: pendente. Prioridade alta, implementar junto aos cards compactos e à prévia sequencial.

## P1 — Avanço imediato ao salvar uma música
Solicitação do proprietário (08/12/2026).
- Ao clicar em Salvar esta, persistir a escolha local, interromper a prévia e avançar imediatamente para o próximo ano cronológico, sem exigir clique adicional.
- Na última rodada (2026), abrir Minha trilha com o estado real de conclusão, mesmo se houver anos anteriores pendentes; não declarar jornada completa indevidamente.
- Permitir voltar aos anos anteriores para rever, substituir ou desfazer escolhas. Não publicar votos automaticamente.
- Testar salvamento por mouse/teclado, player incorporado, persistência, mudança rápida de ano, última rodada e seleção incompleta.
- Estado: pendente. Prioridade alta, junto ao novo fluxo de jogo.

## Atualização v0.22 — decisão final
- Cards compactos e imagens maiores: implementado; captura do card de 1950 revisada.
- Navegação sem scroll desnecessário, aba Sobre e página dedicada de privacidade: implementado e testado.
- Prévia sequencial automática: substituída pelo pedido mais recente de reprodução integral por clique, sem sequência automática.
- Player incorporado ao card: implementado; dimensões mínimas do embed podem exigir rolagem durante reprodução.
- Avanço de ano ao salvar: implementado, incluindo última rodada e seleção incompleta.
- Limitações de mídia: disponibilidade real depende do provedor/região; duas gravações ainda sem vídeo. Sem hospedagem própria de áudio.

## Revisão de lançamento v0.25
- Fluxo de jogo solicitado: implementado em v0.22.
- Contextualização cultural: 77/77 em v0.24.
- Curadoria adicional: 613/770 correspondências; 157 em aberto. Referências de acervo das duas gravações antigas atualizadas, sem vídeo substituto confiável.
- Exportações: JSON, CSV, dois TXT e HTML independente. Spotify direto bloqueado pelas regras de jogos; YouTube direto requer OAuth e revisão de cota. Não contabilizar exportação como integração direta.
- Ranking: operações de escrita serializadas e respostas obsoletas descartadas.
- Direitos de capas e validação regional permanecem abertos. Manter piloto noindex até decisão explícita sobre lançamento público.

## Revisão v0.26
- 711/770 faixas com correspondência documental adicional (98 novas); 59 ainda pendentes. Revisão manual preserva IDs e versões originais.
- Referências por faixa disponíveis na aba Sobre; informações de acervo e edição comercial atualizadas.
- Pendências externas permanecem: duas faixas sem vídeo incorporável verificado, direitos de capas, integração direta autorizada e disponibilidade regional. Não considerar essas etapas concluídas.

## v0.27 - Acervo rotativo solicitado
- Implementado: 7603 entradas anuais, cinco fixas e cinco rotativas, busca no acervo e escolhas preservadas; 2026 permanece com dez faixas oficiais.
- Proximo trabalho de curadoria: auditar as 6833 entradas novas, expandir a base de 2026 quando houver fontes anuais compativeis, e avaliar analise agregada com consentimento e denominador de exposicao. Ver docs/ANALYTICS.md.

## v0.28 - Qualidade do acervo ampliado
- 3730 entradas adicionais com correspondencia documental; total 4441/7603 incluindo acervo original.
- 280 IDs consultados; 106 entradas de aviso excluidas do sorteio, mantendo escolha e busca. Quatro correcoes adicionais de credito/video.
- Continuar auditoria cumulativa em lotes, priorizando hits e distribuindo posicoes entre anos; nao confundir metadados com reproducao real.

## v0.29 - Auditoria de midia
- 884 IDs consultados; 1033 entradas adicionais com status (915 titulo compativel, 12 revisao, 106 sem gravacao). 5800 ainda sem status.
- 3 links corrigidos e 9 ajustes de titulo/credito, preservando IDs. Status visivel em Sobre.
- Curadoria e demais pendencias continuam abertas.

## v0.30 - Auditoria e rotacao
- 1484 IDs consultados, 1667 entradas adicionais com status. 5166 ainda sem status.
- 12 ajustes de credito/titulo e uma gravacao nao confirmada excluida do sorteio. Preferencia documental em uma vaga, sem eliminar exploracao.

## v0.31 - Busca e auditoria
- 2086 IDs consultados, 2301 entradas adicionais com status; 4532 ainda sem status. 145 avisos/correcoes acumulados.
- Busca sem acentos e aliases corrigidos; dois videos oficiais substituidos, sete ajustes de titulo/credito e um novo aviso excluido do sorteio.

## v0.32 - Compartilhamento e identidade visual
- Arte aprovada aplicada aos 3 banners sociais, favicon e icones; compartilhamento nativo com fallback e cartoes pessoais. Testes automatizados aprovados. Validacao real do cache e exibicao nos aplicativos externos ainda pendente.

## v0.33 - Midia e acessibilidade
- 2688 IDs consultados, 2932 entradas adicionais com status, 3901 restantes. 162 correcoes/avisos acumulados.
- Dois videos oficiais corrigidos, 14 ajustes de credito/titulo. 32 estados sem violacoes automaticas detectadas; testes de acessibilidade ampliados.

## v0.34 - Auditoria e notas de gravacao
- 3288 IDs consultados, 3562 entradas adicionais com status (52,13%), 3271 restantes; 183 correcoes/avisos acumulados.
- 19 ajustes de titulo/credito e duas gravacoes inadequadas retiradas do sorteio. Notas expansiveis na busca do acervo; testes de regressao aprovados.

## v0.35 - Auditoria
- 3888 IDs consultados, 4185 entradas adicionais com status (61,25%), 2648 restantes. 192 correcoes/avisos acumulados.
- Nove ajustes de titulo/credito, regressao aprovada.

## v0.36 - Primeira auditoria de metadados completa
- 6487 IDs consultados; 6833 entradas adicionais com status: 6676 titulos compativeis, 121 sem gravacao, 36 em revisao. Nenhuma sem status.
- Sorteio exclui pendencias de midia automaticamente, sem remover escolhas existentes. Status obrigatorio no carregamento e manifesto. Continuar revisao humana, validacao real e curadoria documental.
