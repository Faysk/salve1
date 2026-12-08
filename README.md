# Salve 1 — música
770 faixas, 1950–2026 (10 por ano). 1950–2025: https://maistocadas.mus.br/paradas-anuais/; 2026: https://newsroom.spotify.com/2026-12-02/2026-retrospectiva-top-artistas-musicas-albuns-podcasts-audiolivros/ (Wrapped Brasil; streaming, divulgado 02/12; método diferente). Cada rodada referencia a fonte. Curadoria cruzada pendente. Miniaturas de vídeo, não necessariamente capas originais. Reprodução integral sob demanda por iframe oficial do YouTube no card ativo; disponibilidade depende de região e provedor. Um único iframe, removido ao trocar de faixa/ano/aba; sem avanço automático entre músicas. Salvar avança ao próximo ano. Sem hospedagem de áudio. Seleção local por vídeo, preservada entre versões. Ranking comunitário voluntário: D1 EU isolado, ano/faixa/hash SHA-256 de UUID aleatório do navegador; sem nome, email ou armazenamento explícito de IP. Um voto por identificador/ano; pode ser alterado ou retirado; vulnerável a múltiplos navegadores/identificadores, não pesquisa representativa. Efeito sonoro original e opcional, desligado por padrão. Teste local Playwright 390x844, 1280x720, 1440x900 e 1920x900 (mídia externa interceptada): navegação, troca de iframe, persistência, 2026, ranking UI, som, ausência de overflow PASS; não valida a reprodução de todos os vídeos. Worker isolado salve1.faysk.dev; rollback por versão anterior. Scripts de curadoria e smoke test em scripts/.


## Publicação com validação
1. Atualize a versão no meta salve1-release e nas referências de assets do index.html.
2. Execute python scripts/release_check.py prepare --version 0.16 (use a versão correspondente).
3. Execute python scripts/test_release.py --group all, ou os quatro grupos individualmente. Requer Node, Python, Playwright Chromium e axe-core conforme docs/delivery-v011.md. Não publique se houver falha.
4. Commit e push; faça deploy do Worker salve1 com o Wrangler autorizado.
5. Execute python scripts/release_check.py remote. Não considere o deploy validado até passar; se houver divergência persistente, investigue antes de nova publicação ou rollback explícito.


## Curadoria segura
O comando python scripts/curate.py FIRST LAST (1950–2025) gera docs/catalog-candidates.json para revisão, sem alterar public/catalog.json. O manifesto de identidades bloqueia mudanças acidentais de IDs e ordem. Não substitua uma música por outra reutilizando seu ID: migre escolhas e votos explicitamente. Notas e versões alternativas não alteram a seleção.
