# Entrega v0.19 — feedback visual e transições
- Selo SALVA sobre a miniatura, com oito estilos de época. Não intercepta cliques, não altera dimensões dos cards, é decorativo; botão mantém aria-pressed e nome acessível.
- Transições direcionais do ano, animação do símbolo da época ao cruzar décadas e entrada escalonada das faixas. Não atrasam troca de rodada nem bloqueiam controles. Respeitam preferência de movimento reduzido.
- Feedback textual ao completar cada década e a trilha de 77 anos, sem publicar votos. Repetir a escolha atual não dispara novo som.
- Testes de 77 seleções em quatro resoluções (308 cenários), selo único, substituição, desfazer, recarregar, movimento reduzido, animações e conclusão. Primeira execução conjunta excedeu limite do bridge; execução separada passou.
- Sem alteração no catálogo, IDs ou D1. Avaliação por DOM, não inspeção humana de screenshots nem reprodução real.