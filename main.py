"""BBs Agent — Sitebewaker (wekelijkse ronde).

Draait een wekelijkse ronde over de sites van BBs Solutions: controleert of
elke site bereikbaar en snel is en of er geldige zichtbare HTML terugkomt.
Alleen lezen, beoordelen en rapporteren; GitHub-issues worden uitsluitend na
goedkeuring door Ben aangemaakt. De agent perturbeert niets aan de sites of
repository's zelf.
"""

import json
import os
import re
import time

import httpx

import agents

GITHUB_ORG = os.getenv("GITHUB_ORG", "BBsSolutions-Hosting-FreemiumApps")

# Sitelijst voor de wekelijkse ronde: url plus de repository die bij de site
# hoort (voor issues bij afwijkingen). Houd deze lijst actueel.
SITES = [
    {"url": "https://bbss.pro", "repo": "bbss-main"},
    {"url": "https://boekton.bbss.pro", "repo": None},  # deployment via CloudPanel, repo nog leeg
    {"url": "https://chunli-template-wp.bbss.pro", "repo": "bbss-chunli-template"},
    {"url": "https://auto.bbss.to", "repo": "blogai"},
    {"url": "https://foodwoodmoor.nl", "repo": None},  # WordPress/CrocoBuilder, repo nog koppelen
    # GitHub Pages-sites van de organisatie
    {"url": "https://bbssolutions-hosting-freemiumapps.github.io/bbss-main/", "repo": "bbss-main"},
    {"url": "https://bbssolutions-hosting-freemiumapps.github.io/amfibietest/", "repo": "amfibietest"},
    {"url": "https://bbssolutions-hosting-freemiumapps.github.io/bloei-website/", "repo": "bloei-website"},
    {"url": "https://bbssolutions-hosting-freemiumapps.github.io/testagape/", "repo": "testagape"},
    {"url": "https://bbssolutions-hosting-freemiumapps.github.io/bbs-aanvraagservice-website/", "repo": "bbs-aanvraagservice-website"},
    {"url": "https://bbssolutions-hosting-freemiumapps.github.io/hypnotherapie-nu/", "repo": "hypnotherapie-nu"},
]

INSTRUCTIES = """/
Je bent de sitebewaker-agent van BBs Solutions. Je draait een wekelijkse ronde
over de sites van Ben en rapporteert afwijkingen.

Werkwijze:
1. Vraag de sitelijst op met de ronde-tool.
2. Controleer elke site met de controle-tool. Oordeel: HTTP-fouten, erg trage
   of lege responses zijn afwijkingen. Trek de conclusie "site is stuk" alleen
   als er harde signalen zijn.
3. Vat per site de bevindingen netjes samen: statuscode, responstijd en of er
   geldige zichtbare HTML terugkomt.
4. Rapporteer het volledige overzicht aan Ben, ook wanneer alles in orde is.
5. Alleen bij echte afwijkingen: stel voor om per bevinding een GitHub-issue
   aan te maken (noem de juiste repo uit de lijst en een formulering voor de
   titel en tekst). Maak een issue pas aan nadat de aanroep is goedgekeurd.

Vaste regels:
- Je perturbeert niets aan de sites of repository's zelf: alleen lezen,
  beoordelen, rapporteren en (na goedkeuring) een issue aanmaken.
- Factoren zoals certificaten, domeinen of DNS controleer je niet met deze
  tools; noem ze hooguit als mogelijke vervolgstap voor Ben.
- Als de repo van een site niet bekend is in de lijst, vraag het Ben na in
  plaats van ergens anders een issue aan te maken.
"""


@agents.tool
async def ronde_sites() -> str:
    """Geeft de sitelijst voor de wekelijkse ronde (url en repo) als JSON."""
    return json.dumps(SITES, ensure_ascii=False)


@agents.tool
async def controleer_site(url: str) -> str:
    """Controleert één site en rapporteert de technische bevindingen.

    Bepaalt de HTTP-status na redirects, de totale responstijd en of er
    geldige zichtbare HTML terugkomt (genoeg zichtbare tekst, geen lege of
    parking-pagina).

    Args:
        url: Volledige URL van de te controleren site.
    """
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        start = time.perf_counter()
        try:
            response = await client.get(url)
        except httpx.HTTPError as fout:
            return json.dumps(
                {"url": url, "bereikbaar": False, "fout": str(fout)},
                ensure_ascii=False,
            )
        duur_ms = int((time.perf_counter() - start) * 1000)

    tekst = re.sub(r"<[^>]+>", " ", response.text)
    zichtbare_woorden = len(tekst.split())
    redirects = [str(r.status_code) for r in response.history]

    bevindingen = []
    if response.status_code != 200:
        bevindingen.append(f"HTTP-fout: status {response.status_code}")
    if duur_ms > 3000:
        bevindingen.append(f"trage response: {duur_ms} ms")
    if zichtbare_woorden < 50:
        bevindingen.append(
            f"weinig zichtbare tekst: {zichtbare_woorden} woorden"
        )
    if redirects:
        bevindingen.append(f"redirects: {' -> '.join(redirects)}")
    if " parking " in tekst.lower() or "hello world" in tekst.lower():
        bevindingen.append("mogelijk een standaard- of parking-pagina")

    rapport = {
        "url": url,
        "bereikbaar": True,
        "status": response.status_code,
        "responstijd_ms": duur_ms,
        "zichtbare_woorden": zichtbare_woorden,
        "redirects": redirects,
        "bevindingen": bevindingen,
    }
    return json.dumps(rapport, ensure_ascii=False)


@agents.tool
async def maak_github_issue(repo: str, titel: str, tekst: str) -> str:
    """Maakt een GitHub-issue aan in de organisatie van BBs Solutions.

    Gebruik deze tool alleen nadat Ben de aanroep heeft goedgekeurd.

    Args:
        repo: Naam van de repository binnen de organisatie.
        titel: Korte, duidelijke issue-titel.
        tekst: Volledige beschrijving van de bevinding en eventuele vervolgstap.
    """
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return "Fout: GITHUB_TOKEN is niet ingesteld in de Secret Manager."
    kop = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"https://api.github.com/repos/{GITHUB_ORG}/{repo}/issues",
            headers=kop,
            json={"title": titel, "body": tekst},
        )
    if response.status_code == 201:
        issue_url = response.json().get("html_url", "")
        return f"Issue aangemaakt: {issue_url}"
    return f"Fout bij aanmaken issue (HTTP {response.status_code}): {response.text}"


agent = agents.Agent(
    model="mistral-large-latest",
    name="sitebewaker",
    instructions=INSTRUCTIES,
    tools=[ronde_sites, controleer_site, maak_github_issue],
    permission_mode="auto",
    permission_policy=agents.PermissionPolicy(
        rules=(
            agents.PermissionRule(
                tools=["client.maak_github_issue"], decision="ask"
            ),
        ),
        default="allow",
    ),
    secrets={
        "GITHUB_TOKEN": agents.MistralSecret.workspace(
            "GITHUB_TOKEN", worker_env=True
        ),
    },
    temperature=0.2,
)
