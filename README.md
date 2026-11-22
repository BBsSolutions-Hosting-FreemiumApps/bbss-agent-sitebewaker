# bbss-agent-sitebewaker

Managed agent van BBs Solutions, gebouwd met de Mistral Agents SDK (versie 1.1.3).
De agent draait een wekelijkse ronde over de sites van BBs Solutions: hij controleert
of elke site bereikbaar en snel is en of er geldige zichtbare HTML terugkomt.
De agent perturbeert niets; GitHub-issues worden uitsluitend na goedkeuring aangemaakt.

## Wat de agent doet
- Vraagt de sitelijst op (url plus bijbehorende repository).
- Controleert per site de HTTP-status, redirects, responstijd en zichtbare tekst.
- Rapporteert het volledige overzicht, ook wanneer alles in orde is.
- Stelt bij echte afwijkingen een GitHub-issue voor (titel en tekst), en maakt die
  pas aan nadat Ben de aanroep heeft goedgekeurd.

## Sitelijst onderhouden
De lijst staat in `main.py` als `SITES`. Voeg nieuwe sites daar toe met de naam
van de bijbehorende repository in de organisatie; gebruik `None` als de repo nog
niet gekoppeld is.

## Bestanden
- `main.py` — definitie van de agent, de instructies en de drie tools
- `pyproject.toml` — projectnaam en dependencies
- `.env.example` — voorbeeldomgeving voor lokaal gebruik
- `AGENTS.md` — vaste werkwijze voor AI-assistenten op deze repository

## Benodigdheden
- Python 3.12 of nieuwer
- uv (https://docs.astral.sh/uv/)
- Een MISTRAL_API_KEY met workflows ingeschakeld (Mistral Studio)
- De GitHub-connector gekoppeld in Mistral Studio (nodig voor de deploy)
- Een GITHUB_TOKEN met rechten om issues aan te maken in de organisatie

## Secrets (Mistral Studio Secret Manager)
| Naam | Doel |
| --- | --- |
| GITHUB_TOKEN | Issues aanmaken in BBsSolutions-Hosting-FreemiumApps |

De omgevingsvariabele `GITHUB_ORG` (standaard `BBsSolutions-Hosting-FreemiumApps`)
kan desgewenst worden aangepast.

## Installeren en deployen
```bash
uv sync
cp .env.example .env   # vul MISTRAL_API_KEY in
uv run --env-file .env agents deploy
```

Na een geslaagde deploy is de agent zichtbaar en bruikbaar in Vibe onder Agents.
Start de wekelijkse ronde bijvoorbeeld met een bericht als: "Doe de wekelijkse
ronde en rapporteer de bevindingen."
