# Entrega v0.21 — comparação entre amigos
- Comparação local de duas seleções por ano, a partir de link compartilhado. Percentual considera somente anos com escolha dos dois; zero sobreposição não gera percentual. Exibe coincidências, diferenças e anos pendentes de um jogador, com filtros.
- Entrada pela coleção ou pela trilha recebida. Links são analisados localmente, com validação da origem, estrutura, anos e IDs, sem abrir URLs arbitrárias. Links de compartilhamento continuam compatíveis.
- Convite para compartilhar a própria trilha usa o diálogo existente. Não cria contas, ranking paralelo, notificações ou desafios assíncronos. Não interpreta coincidência como afinidade pessoal.
- Testes em 320/390/1280: 50%, 100%, ausência de sobreposição, filtros, links inválidos/repetidos, fluxo de convidado, preservação da seleção e ausência de POST. Core, compartilhamento e jornada aprovados.
- Catálogo, IDs e D1 inalterados. Mídias externas interceptadas, sem inspeção visual humana.