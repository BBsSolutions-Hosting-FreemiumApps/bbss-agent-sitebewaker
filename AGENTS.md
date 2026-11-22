# AGENTS.md — bbss-agent-sitebewaker

## Project
Managed agent (Mistral Agents SDK 1.1.3) die een wekelijkse ronde over de sites
van BBs Solutions draait. Alleen lezen en rapporteren; het aanmaken van een
GitHub-issue vereist expliciete goedkeuring van Ben (permission rule
decision="ask" op maak_github_issue).

## Vaste regels voor elke AI-assistent op deze repository
1. Audit eerst: bij elke wijzigingsopdracht eerst een ronde die alleen
   rapporteert. Fixes pas na expliciete goedkeuring van Ben.
2. Nooit twee AI-tools tegelijk op dezelfde repository.
3. Antwoorden in het Nederlands; code, identifiers en termen mogen Engels zijn.
4. Geen nieuwe dependencies zonder overleg met Ben.
5. Secrets (GITHUB_TOKEN) staan in de Mistral Studio Secret Manager en komen
   nooit in deze repository.
6. Wijzigingen aan de sitelijst `SITES` in `main.py` alleen in overleg met Ben;
   elke site hoort bij een bekende repository, of bij `None` als die er nog niet is.
7. De agent perturbeert nooit sites of repository's: alleen lezen, beoordelen,
   rapporteren en (na goedkeuring) een issue aanmaken.
