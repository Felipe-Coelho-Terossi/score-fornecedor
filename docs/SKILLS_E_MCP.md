# Skills e MCP

> Regra: listar APENAS o que esta solução específica precisa. Não adicionar nada "porque existe".

## MCP — necessário?

**Supabase MCP (opcional, recomendado se a configuração for rápida):** permite ao Claude Code consultar e manipular o banco Supabase diretamente durante o desenvolvimento, sem você sair do fluxo. Útil para criar tabelas, conferir dados de seed e debugar queries.
- **Por que pode valer:** acelera a fase de banco (criar as 4 tabelas, carregar seeds, validar).
- **Por que é opcional:** se a configuração do MCP custar mais que alguns minutos no dia, NÃO vale — dá para fazer tudo via SQL no painel do Supabase ou via cliente Python. Decidir no momento, conforme orientação do agente Desenvolvedor.

Nenhum outro MCP é necessário. As fontes de dados públicas são acessadas via HTTP comum (requests/httpx), não precisam de MCP.

## Skills do Claude Code — recomendadas

**Skill: criar endpoint FastAPI no padrão do projeto.** Há 5+ endpoints seguindo a mesma convenção (resposta `{success, data, error}`, validação Pydantic, chamada a um service). Uma skill que encapsula esse padrão evita repetição e mantém consistência.
- **Quando criar:** depois do primeiro endpoint funcionar, transformar o padrão em skill para os demais.

**Skill: cálculo e validação de score.** O guard-rail (clamp + normalização dos pesos antes de calcular) é aplicado em mais de um ponto. Encapsular como skill/utilitário garante que a regra anti-alucinação nunca seja esquecida.

Nenhuma outra skill é necessária. Frontend é simples (HTML/Tailwind/JS), não justifica skill própria.

## Recursos nativos do Claude Code a usar (orientação para o agente Desenvolvedor)
- **Subagent de exploração** para investigar formato de resposta de uma API pública incerta (ex: DataJud) sem poluir o contexto principal.
- **Plan mode** antes de montar a engine de score (é o núcleo do sistema — errar a estrutura aqui custa caro).
- Os **subagents Sentinela** (leve/pesado) já estão configurados em `.claude/agents/` para os checkpoints de QA e segurança.
