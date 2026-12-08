# Entrega v0.15 — controle das prévias
- Navegação anterior/próxima somente por ação do jogador, pula faixas sem vídeo e preserva um único iframe. Repetir recria a mesma prévia; salvar dentro do player usa a escolha local e não publica voto.
- Estado da seleção sincronizado entre card e player. Erros 2/5/100/101/150/153 tratados segundo documentação oficial https://developers.google.com/youtube/iframe_api_reference.
- Controles fora da área do iframe, sem ocultar controles oficiais. O player continua sendo o embed oficial do YouTube; sem extração ou hospedagem de áudio.
- Teste em 320/390/1280/1920 px: navegação, repetição, troca, seleção, fechamento, erros simulados e um iframe. Regressão dos fluxos existentes. Não comprova reprodução real ou disponibilidade regional.
- Primeira tentativa de escrita não foi aplicada pelo bridge; alterações reaplicadas em partes e confirmadas por diff e testes.
- Catálogo, banco de votos e IDs preservados.