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
