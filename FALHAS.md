# Falhas corrigidas

| Data | O que quebrou | Menor correção | Tipo |
|---|---|---|---|
| 2026-12-20 | Consulta falhou com a transcrição real “lembete” | Reconhecer a variante observada na consulta do agente de exemplo e testar sua memória | infra |
| 2026-12-20 | O teto inicial da execução cortava a espera legítima da vaga da GPU | Usar teto separado para a fila e para o processamento | infra |
