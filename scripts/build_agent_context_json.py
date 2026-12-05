#!/usr/bin/env python3
"""
Build a single comprehensive JSON context file for an AI agent:
every public mention of Zazie Productions / Zazie Kanwar-Torge plus
full Zazie Productions context, aggregated from the repo's canonical data.

Reads (source of truth — never edited here):
  data/master/consolidated_directory.json   755 records + 73 engine endpoints
  data/master/project_clusters.json         124 curated projects + links
  data/master/listen_links.csv              61 compilation appearances
  data/master/register_link_map.csv         Accomplishment Register -> links
  registry/magazine_zine_features/feature_directory.json   19 editorial features
  registry/web_presence_expansion/entity_map.csv           external identities
  registry/notion_bridge/notion_object_map.csv             Notion bridge objects

Writes:
  agent/zazie_mentions_context.json   LU JSON export: top-level "entries"
                                       array (all 755 mentions) + "memories"
                                       array (Zazie Productions context)
  agent/zazie_mentions_context.md     LU Markdown export (readable summary)

Re-run after any census change (after ingest step 1). Pure stdlib.
"""

import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent" / "zazie_mentions_context.json"
OUT_MD = ROOT / "agent" / "zazie_mentions_context.md"


def load_json(rel):
    with open(ROOT / rel, encoding="utf-8") as fh:
        return json.load(fh)


def load_csv(rel):
    with open(ROOT / rel, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    census = load_json("data/master/consolidated_directory.json")
    clusters = load_json("data/master/project_clusters.json")
    features = load_json("registry/magazine_zine_features/feature_directory.json")
    listen_links = load_csv("data/master/listen_links.csv")
    register_links = load_csv("data/master/register_link_map.csv")
    entity_map = load_csv("registry/web_presence_expansion/entity_map.csv")
    notion_map = load_csv("registry/notion_bridge/notion_object_map.csv")

    records = census["records"]
    endpoints = census["engine_endpoints"]
    projects = clusters["projects"]

    # ---- statistics -------------------------------------------------------
    by_tier = Counter(r["tier"] for r in records)
    by_status = Counter(r["status"] for r in records)
    by_category = Counter(r["category"] for r in records)
    by_target = Counter(r["target"] for r in records)
    by_host = Counter(r["host"] for r in records)
    dated = sorted(
        r["date"] for r in records
        if r["date"] and r["date"] not in ("Unknown", "-", "—")
        and any(ch.isdigit() for ch in r["date"])
    )

    # ---- entries: every catalogued public appearance ----------------------
    # LU JSON export: the top-level "entries" array is the full census.
    entries = []
    for r in records:
        entries.append({
            "rank": r.get("rank"),
            "url": r.get("url"),
            "host": r.get("host"),
            "target_name": r.get("target"),
            "category": r.get("category"),
            "topic": r.get("topic"),
            "tier": r.get("tier"),
            "status": r.get("status"),
            "date": r.get("date"),
            "title": r.get("title"),
            "credibility_score": r.get("score"),
            "primary_record": r.get("primary"),
            "evidence_notes": r.get("notes"),
            "flags": r.get("flags"),
            "flag_reasons": r.get("flag_reasons"),
            "found_in_sources": r.get("sources"),
        })
    entries.sort(key=lambda m: (m["rank"] if m["rank"] is not None else 9999))

    # ---- projects: curated clusters with their links ----------------------
    project_list = []
    for p in projects:
        project_list.append({
            "project_id": p.get("id"),
            "name": p.get("name"),
            "kind": p.get("kind"),
            "year": p.get("year"),
            "artist_role": p.get("artist_role"),
            "summary": p.get("summary"),
            "anchor_url": p.get("anchor"),
            "source": p.get("source"),
            "link_count": len(p.get("links", [])),
            "links": p.get("links", []),
        })

    # ---- magazine / zine features -----------------------------------------
    feature_list = features.get("feature_directory", [])

    # ---- compilation appearances (listen links) ----------------------------
    compilations = []
    for row in listen_links:
        compilations.append({
            "n": row.get("#"),
            "compilation": row.get("compilation"),
            "track": row.get("track"),
            "label": row.get("label"),
            "discogs_url": row.get("discogs"),
            "listen_url": row.get("listen_url"),
            "listen_status": row.get("listen_status"),
            "found_via": row.get("found_via"),
        })

    # ---- accomplishment register links -------------------------------------
    register = []
    for row in register_links:
        register.append({
            "section": row.get("Section"),
            "entry_no": row.get("EntryNo"),
            "register_entry": row.get("RegisterEntry"),
            "public_link": row.get("LinkList"),
            "status": row.get("Status"),
            "notes": row.get("Notes"),
        })

    # ---- external identities (entity map) ----------------------------------
    identities = []
    for row in entity_map:
        identities.append({
            "system": row.get("system"),
            "entity_name": row.get("entity_name"),
            "identifier": row.get("identifier"),
            "url": row.get("url"),
            "connects_to": row.get("connects_to"),
            "record_type": row.get("record_type"),
            "authored_by": row.get("authored_by"),
            "status": row.get("status"),
            "conflict_or_duplicate": row.get("conflict_or_duplicate"),
            "evidence_level": row.get("evidence_level"),
            "notes": row.get("notes"),
            "date_checked": row.get("date_checked"),
        })

    # ---- notion bridge ------------------------------------------------------
    notion_objects = []
    for row in notion_map:
        notion_objects.append({
            "object_key": row.get("ObjectKey"),
            "notion_object": row.get("NotionObject"),
            "notion_type": row.get("NotionType"),
            "notion_id": row.get("NotionID"),
            "notion_url": row.get("NotionURL"),
            "repo_artifact": row.get("RepoArtifact"),
            "relationship": row.get("Relationship"),
            "direction": row.get("Direction"),
            "verified_on": row.get("VerifiedOn"),
            "evidence_note": row.get("EvidenceNote"),
        })

    # ---- memories: Zazie Productions context as discrete memory objects ---
    # LU JSON export: the top-level "memories" array is the context layer.
    memories = [
        {
            "id": "identity",
            "type": "identity",
            "title": "Who is Zazie Productions",
            "content": (
                "Zazie Productions is the project alias of Zazie Kanwar-Torge, an "
                "Asheville, North Carolina-based experimental musician, composer, sound "
                "designer, filmmaker and radio artist. Contact: zaziediya@gmail.com. "
                "Official channels: zazieproductions.bandcamp.com, github.com/zazieproductions "
                "(Zazie Productions LLC), substack.com/@zazieproductions."
            ),
        },
        {
            "id": "biography",
            "type": "biography",
            "title": "Biography",
            "content": (
                "Zazie Kanwar-Torge is an Asheville-based experimental musician, composer, sound "
                "designer, filmmaker and radio artist working under the name Zazie Productions. "
                "A 2020 Pulitzer Center 'Local Letters for Global Change' finalist (written while a "
                "student at Francine Delany New School), they later became a go-to composer for "
                "psychological horror (BillboardWire profile, 2026-06-12). Their work spans "
                "experimental music releases on Bandcamp and netlabels, a commissioned radio piece "
                "for the Black Mountain College Museum + Arts Center (BMC Radio Art, 2021), and "
                "stop-motion filmmaking — the 5-minute short PHANTOM REQUIEM (2024), written, "
                "directed, composed and produced by them, won a Jury Special Mention at Winter "
                "Screenings 2024 and toured internationally in programmes such as Films for Freedom "
                "(Film-Makers' Cooperative / Canyon Cinema, 2025)."
            ),
        },
        {
            "id": "disciplines",
            "type": "disciplines",
            "title": "Disciplines",
            "content": [
                "Experimental / electronic music composition and production",
                "Film scoring and sound design (psychological horror)",
                "Stop-motion filmmaking (writer/director/composer/producer)",
                "Radio art / commissioned broadcast work",
                "Writing (Pulitzer Center finalist letter, 2020)",
            ],
        },
        {
            "id": "identity-split",
            "type": "identity_note",
            "title": "Identity split across databases",
            "content": (
                "The same body of work is recorded under two names across databases: "
                "IMDb person nm17333332 is 'Zazie Kanwar-Torge' while TMDB person 5112050, "
                "MusicBrainz artist b610b4cb-87da-44d7-a262-2bd65fb8098c and Discogs artist "
                "11354435 are 'Zazie Productions'. MusicBrainz type is 'Person, US' with no "
                "Wikidata/ISNI/VIAF links; no Wikidata item exists for either name (checked 2026-09-05)."
            ),
        },
        {
            "id": "notable-works",
            "type": "works",
            "title": "Notable works",
            "content": [
                {
                    "title": "PHANTOM REQUIEM",
                    "kind": "Stop-motion short film, 5 minutes",
                    "year": "2024",
                    "role": "Writer, director, composer and producer",
                    "recognition": "Jury Special Mention, Winter Screenings 2024; toured in Films for Freedom (Film-Makers' Cooperative / Canyon Cinema, 2025) and The Freedom to Control (Visualcontainer / Pebbles Underground)",
                    "key_urls": [
                        "https://pebblesunderground.art/video/phantom-requiem",
                        "https://www.imdb.com/title/tt19369318",
                        "https://www.themoviedb.org/movie/1328893",
                    ],
                },
                {
                    "title": "BMC RADIO ART — 'Cheaper Impressions'",
                    "kind": "Commissioned radio work, 30 minutes",
                    "year": "2021",
                    "role": "Commissioned radio artist, Black Mountain College Museum + Arts Center",
                    "key_urls": [
                        "https://www.blackmountaincollege.org/broadcast-bmc-radio-artist-zazie-productions",
                    ],
                },
                {
                    "title": "Sellotape (Super Deluxe Edition)",
                    "kind": "Music release (Bandcamp)",
                    "key_urls": ["https://zazieproductions.bandcamp.com/album/sellotape-super-deluxe-edition"],
                },
                {
                    "title": "Anesthesia for the Signal Age",
                    "kind": "Music release (Bandcamp)",
                    "key_urls": ["https://zazieproductions.bandcamp.com/album/anesthesia-for-the-signal-age"],
                },
            ],
        },
        {
            "id": "recognition",
            "type": "recognition",
            "title": "Recognition and press highlights",
            "content": [
                "Pulitzer Center — Finalist, Local Letters for Global Change (2020): https://pulitzercenter.org/zazie-kanwar-torge-finalist-local-letters-global-change",
                "BillboardWire — 'How an Underground Experimental Musician Became a Go-To Composer for Psychological Horror' (2026-06-12)",
                "Black Mountain College Museum + Arts Center — commissioned BMC Radio Artist (2021)",
                "Winter Screenings 2024 — Jury Special Mention for PHANTOM REQUIEM",
                "Film-Makers' Cooperative / Canyon Cinema — Films for Freedom touring programme (2025)",
            ],
        },
        {
            "id": "external-identities",
            "type": "identities",
            "title": "External database identities",
            "content": identities,
        },
        {
            "id": "methodology",
            "type": "methodology",
            "title": "Census methodology",
            "content": {
                "what_this_is": "An exact-name census: every public appearance of 'Zazie Productions' or 'Zazie Kanwar-Torge' (exact string, in quotes) found through documented search-engine passes, registry research and user-submitted intake.",
                "search_discipline": "Every query retains one complete exact target phrase in quotation marks. No variants, aliases, fuzzy matches.",
                "research_baseline": "2026-09-05, extended by four user-submitted intake passes (three on 2026-09-15, one on 2026-09-24) through 2026-09-24.",
                "evidence_rule": "A link enters the census only when the exact name is seen rendering on the page. Tier D (low-trust/spam/syndication) is quarantined: printed last, marked, never promoted without new evidence.",
                "trust_tiers": {
                    "A": "Strongest evidence — verified exact-name appearance (#0b6e4f)",
                    "B": "Solid, well-supported (#1a73e8)",
                    "C": "Partial or thinner support (#b06000)",
                    "D": "Low-trust — quarantined rows, do not cite (#8c1d18)",
                },
                "honesty_note": "This inventory is limited to verified public pages found through documented exact-string searches; it does not prove that no other coverage exists.",
            },
        },
        {
            "id": "agent-working-context",
            "type": "agent_context",
            "title": "Agent working context",
            "content": {
                "mission": "Exact-name census of every public appearance of Zazie Productions and Zazie Kanwar-Torge — backlinks, media features, stream credits, engine indexes, mirror syndication and archival records. Every link tier-ranked (A-D), status-checked and colour-coded.",
                "standing_jobs": [
                    "New user-submitted links -> dated registry/user_submitted_*/ pass + curated master_index.csv row -> ingest -> project pass -> both PDFs -> bump every count.",
                    "New project to curate -> exactly one row in registry/project_sections/projects.csv -> rebuild step 2.",
                    "Link decay / re-verification -> reverify ledger in the pass dir; never edit old ledgers in place.",
                    "Anything that changes counts -> regenerate steps 1-4 and update root README + agent/AGENT_MEMORY.md in the same session.",
                    "Keep the Notion bridge in sync -> refresh the hub page's Where things stand table and Open loops list with the as-of date.",
                ],
                "open_loops": [
                    {"id": "L-001", "loop": "24/7 personal-agent stack (OpenClaw deploy kit, GitHub Actions cron workers, monitoring/heartbeats)", "since": "2026-09-21"},
                    {"id": "L-003", "loop": "Adjacent leads unopened: USL24-01..03 (Castro/Pocket Casts/Overcast show pages of Black Mountain College Radio) + USL15-01..04 (Kinorium titles)", "since": "2026-09-24"},
                    {"id": "L-004", "loop": "Master Directory contents grid paints every chip one row low (toc_extra offsets in build_master_directory_pdf.py)", "since": "2026-09-24"},
                    {"id": "L-005", "loop": "Latent: harvest_csv status test 'verified' in live matches 'unverified' — 0 records affected today", "since": "2026-09-24"},
                    {"id": "L-006", "loop": "Page-map caches only re-measured when absent — delete data/master/.pdf_pagemap.json + .annex_pagemap.json before final builds", "since": "2026-09-24"},
                ],
                "pitfalls_for_agents": [
                    "Never edit the PDFs by hand — regenerate (steps 1-4 in scripts/).",
                    "Never invent links. Every URL enters through a pass ledger with evidence + access log. Tier D is quarantined.",
                    "Projects are curated, never guessed — membership must trace to one rule in projects.csv.",
                    "Counts live in three places (data files, root README, agent/AGENT_MEMORY.md) — change one, change all, same session.",
                    "Memory is never the source of truth — when agent/AGENT_MEMORY.md and data/ disagree, data/ wins.",
                    "Registry column names decide what becomes a record: harvest_csv turns every URL in URL/url/ResultURL/CanonicalURL/Link/link/listen_url/url_or_asset/ArchiveLink/discogs/DuplicateURLs/backlink columns into a census record.",
                    "Words that auto-quarantine: LOWTRUST/SEO-POISON/DOORWAY/SCRAPE-CLONE/PARASITE/PIRATE/AUTO-GENER/FABRICATED/SPAM/HIJACK/SYNDICAT in the first 200 chars of merged notes -> Tier D.",
                    "Always run inside .venv (python3 -m venv .venv && ./.venv/bin/pip install pymupdf reportlab) — the ingest hard-fails without pymupdf (L-007).",
                ],
                "rebuild_commands": [
                    "python3 -m venv .venv && ./.venv/bin/pip install pymupdf reportlab",
                    "./.venv/bin/python scripts/ingest_all_links.py",
                    "./.venv/bin/python scripts/build_project_sections.py --report",
                    "./.venv/bin/python scripts/build_master_directory_pdf.py",
                    "./.venv/bin/python scripts/build_research_annex_pdf.py",
                    "./.venv/bin/python scripts/build_agent_context_json.py",
                ],
            },
        },
    ]

    doc = {
        "schema_version": "1.0",
        "generated": str(date.today()),
        "title": "Zazie Productions — Complete Mentions Census & Artist Context (AI Agent Context File)",
        "description": (
            "Every public appearance of the artist names 'Zazie Productions' and "
            "'Zazie Kanwar-Torge' found by the Comprehensive Backlink Tracker census, "
            "plus full Zazie Productions context: identity, biography, works, recognition, "
            "external database identities, methodology, and the repo's agent working state. "
            "Generated from the repo's canonical data files; regenerate with "
            "scripts/build_agent_context_json.py after any census change."
        ),
        "format": "LU export — JSON with a top-level \"entries\" array (the full census) and a \"memories\" array (Zazie Productions context as discrete memory objects). A Markdown twin (zazie_mentions_context.md) carries the same context in readable form.",
        "how_to_use_this_file": {
            "entries": "entries[] is the full census: one object per public exact-name appearance, ranked 1..755 (rank 1 = strongest evidence). Filter by tier (A strongest -> D quarantined), status, category, host, or target_name.",
            "memories": "memories[] holds the Zazie Productions context as discrete memory objects (identity, biography, notable works, recognition, external identities, methodology, agent working state) — load these first for who/what/where context.",
            "projects": "projects[] groups entries by curated work/project (124 projects). Each carries the artist's role, a summary, an anchor URL, and its links with per-link roles.",
            "magazine_zine_features": "feature_directory detail for the 19 editorial features (Tier A/B), with evidence excerpts and exact phrases as they appear.",
            "compilation_appearances": "61 music-compilation appearances (listen_links) with Discogs + listen URLs.",
            "accomplishment_register_links": "2026 Accomplishment Register entries mapped to their public links.",
            "external_identities": "How the artist is recorded in IMDb, TMDB, MusicBrainz, Discogs, GitHub, Wikidata etc., including identity-split conflicts.",
            "safety": "Tier D entries are quarantined low-trust/spam/syndication — evidence of contamination only, never cite as coverage. Records flagged LOWTRUST/SPAM etc. in evidence_notes must not be treated as real press.",
            "authority": "The repo data files (data/master/, registry/) are the source of truth; this file is a derived snapshot. When in doubt, data/ wins.",
        },

        # =====================================================================
        "zazie_productions_context": {
            "identity": {
                "primary_name": "Zazie Productions",
                "legal_person_name": "Zazie Kanwar-Torge",
                "name_variants_in_census": sorted(by_target.keys()),
                "entity_type": "Solo artist / experimental musician, composer, sound designer, filmmaker and radio artist operating as the project alias 'Zazie Productions'",
                "location": "Asheville, North Carolina, USA (self-described: 'I live in Asheville' — Pulitzer Center finalist bio, 2020)",
                "email": "zaziediya@gmail.com",
                "github_org": "https://github.com/zazieproductions (Zazie Productions LLC; created 2021-06-09; 38 repos; 31 followers as of 2026-09-05)",
                "official_bandcamp": "https://zazieproductions.bandcamp.com",
                "substack": "https://substack.com/@zazieproductions (reader profile @zazieproductions; no newsletter)",
                "identity_split_note": (
                    "The same body of work is recorded under two names across databases: "
                    "IMDb person nm17333332 is 'Zazie Kanwar-Torge' while TMDB person 5112050, "
                    "MusicBrainz artist b610b4cb-87da-44d7-a262-2bd65fb8098c and Discogs artist "
                    "11354435 are 'Zazie Productions'. MusicBrainz type is 'Person, US' with no "
                    "Wikidata/ISNI/VIAF links; no Wikidata item exists for either name (checked 2026-09-05)."
                ),
            },
            "biography_summary": (
                "Zazie Kanwar-Torge is an Asheville-based experimental musician, composer, sound "
                "designer, filmmaker and radio artist working under the name Zazie Productions. "
                "A 2020 Pulitzer Center 'Local Letters for Global Change' finalist (written while a "
                "student at Francine Delany New School), they later became a go-to composer for "
                "psychological horror (BillboardWire profile, 2026-06-12). Their work spans "
                "experimental music releases on Bandcamp and netlabels, a commissioned radio piece "
                "for the Black Mountain College Museum + Arts Center (BMC Radio Art, 2021), and "
                "stop-motion filmmaking — the 5-minute short PHANTOM REQUIEM (2024), written, "
                "directed, composed and produced by them, won a Jury Special Mention at Winter "
                "Screenings 2024 and toured internationally in programmes such as Films for Freedom "
                "(Film-Makers' Cooperative / Canyon Cinema, 2025)."
            ),
            "disciplines": [
                "Experimental / electronic music composition and production",
                "Film scoring and sound design (psychological horror)",
                "Stop-motion filmmaking (writer/director/composer/producer)",
                "Radio art / commissioned broadcast work",
                "Writing (Pulitzer Center finalist letter, 2020)",
            ],
            "notable_works": [
                {
                    "title": "PHANTOM REQUIEM",
                    "kind": "Stop-motion short film, 5 minutes",
                    "year": "2024",
                    "role": "Writer, director, composer and producer",
                    "recognition": "Jury Special Mention, Winter Screenings 2024; toured in Films for Freedom (Film-Makers' Cooperative / Canyon Cinema, 2025) and The Freedom to Control (Visualcontainer / Pebbles Underground)",
                    "key_urls": [
                        "https://pebblesunderground.art/video/phantom-requiem",
                        "https://www.imdb.com/title/tt19369318",
                        "https://www.themoviedb.org/movie/1328893",
                    ],
                },
                {
                    "title": "BMC RADIO ART — 'Cheaper Impressions'",
                    "kind": "Commissioned radio work, 30 minutes",
                    "year": "2021",
                    "role": "Commissioned radio artist, Black Mountain College Museum + Arts Center",
                    "key_urls": [
                        "https://www.blackmountaincollege.org/broadcast-bmc-radio-artist-zazie-productions",
                    ],
                },
                {
                    "title": "Sellotape (Super Deluxe Edition)",
                    "kind": "Music release (Bandcamp)",
                    "key_urls": ["https://zazieproductions.bandcamp.com/album/sellotape-super-deluxe-edition"],
                },
                {
                    "title": "Anesthesia for the Signal Age",
                    "kind": "Music release (Bandcamp)",
                    "key_urls": ["https://zazieproductions.bandcamp.com/album/anesthesia-for-the-signal-age"],
                },
            ],
            "recognition_and_press_highlights": [
                "Pulitzer Center — Finalist, Local Letters for Global Change (2020): https://pulitzercenter.org/zazie-kanwar-torge-finalist-local-letters-global-change",
                "BillboardWire — 'How an Underground Experimental Musician Became a Go-To Composer for Psychological Horror' (2026-06-12)",
                "Black Mountain College Museum + Arts Center — commissioned BMC Radio Artist (2021)",
                "Winter Screenings 2024 — Jury Special Mention for PHANTOM REQUIEM",
                "Film-Makers' Cooperative / Canyon Cinema — Films for Freedom touring programme (2025)",
            ],
            "external_identities": identities,
            "official_channels_in_census": [
                {"host": "zazieproductions.bandcamp.com", "mentions": by_host.get("zazieproductions.bandcamp.com", 0)},
                {"host": "github.com", "mentions": by_host.get("github.com", 0)},
                {"host": "instagram.com", "mentions": by_host.get("instagram.com", 0)},
                {"host": "youtube.com", "mentions": by_host.get("youtube.com", 0)},
            ],
        },

        # =====================================================================
        "census_methodology": {
            "what_this_is": "An exact-name census: every public appearance of 'Zazie Productions' or 'Zazie Kanwar-Torge' (exact string, in quotes) found through documented search-engine passes, registry research and user-submitted intake.",
            "search_discipline": "Every query retains one complete exact target phrase in quotation marks. No variants, aliases, fuzzy matches.",
            "research_baseline": "2026-09-05, extended by four user-submitted intake passes (three on 2026-09-15, one on 2026-09-24) through 2026-09-24.",
            "pipeline": "sources/ (raw inputs) -> registry/ (per-pass evidence ledgers) -> scripts/ingest_all_links.py -> data/master/ (canonical) -> two colour-coded PDFs (Master Directory + Research Annex).",
            "evidence_rule": "A link enters the census only when the exact name is seen rendering on the page. Tier D (low-trust/spam/syndication) is quarantined: printed last, marked, never promoted without new evidence.",
            "trust_tiers": {
                "A": "Strongest evidence — verified exact-name appearance (#0b6e4f)",
                "B": "Solid, well-supported (#1a73e8)",
                "C": "Partial or thinner support (#b06000)",
                "D": "Low-trust — quarantined rows, do not cite (#8c1d18)",
            },
            "status_values": {
                "verified": "worked / live",
                "search-index verified": "verified in the search index",
                "verified-partial": "partially verified",
                "partial": "partially verified",
                "unverified": "unreachable / unchecked",
                "broken": "blocked / broken",
                "lead": "lead, or archive-only",
                "not-probed-safety": "deliberately not probed (safety)",
            },
            "credibility_score": "Per-record 0-100 score; >=80 high, 62-79 good, 45-61 middling, 28-44 weak, <28 poor.",
            "project_curation_rule": "Projects are curated, never guessed: a link joins a project only via a rule in registry/project_sections/projects.csv (alias in URL/title, documented URL pin, or evidence-note phrase). No fuzzy matching.",
            "honesty_note": "This inventory is limited to verified public pages found through documented exact-string searches; it does not prove that no other coverage exists.",
        },

        # =====================================================================
        "statistics": {
            "total_mentions": len(records),
            "engine_endpoints": len(endpoints),
            "canonical_url_rows": 635,
            "media_types": 14,
            "curated_projects": len(projects),
            "multi_link_projects": clusters["counts"]["multi_link_projects"],
            "single_link_projects": clusters["counts"]["single_link_projects"],
            "links_in_projects": clusters["counts"]["links_in_multi_link_projects"] + clusters["counts"]["links_in_single_link_projects"],
            "links_with_no_project": clusters["counts"]["unassigned_links"],
            "compilation_appearances": len(compilations),
            "magazine_zine_features": len(feature_list),
            "accomplishment_register_links": len(register),
            "date_span": {"earliest": dated[0] if dated else None, "latest": dated[-1] if dated else None, "dated_records": len(dated)},
            "by_tier": dict(by_tier),
            "by_status": dict(by_status),
            "by_target_name": dict(by_target),
            "by_category": dict(by_category),
            "top_hosts": dict(by_host.most_common(30)),
        },

        # =====================================================================
        "entries": entries,
        "memories": memories,
        "projects": project_list,
        "magazine_zine_features": {
            "metadata": features.get("metadata"),
            "inventory_summary": features.get("feature_inventory_summary"),
            "features": feature_list,
            "excluded_publication_mentions": features.get("excluded_publication_mentions"),
            "unresolved_feature_leads": features.get("unresolved_feature_leads"),
            "methodology_notes": features.get("methodology_notes"),
        },
        "compilation_appearances": compilations,
        "accomplishment_register_links": register,
        "engine_endpoints": endpoints,

        # =====================================================================
        "notion_bridge": {
            "contract": "The repo is the source of truth; Notion is a mirror + intake point, never a census source. A Notion Coverage/Submissions row is a candidate — it enters the census only through a dated pass after the exact name is seen rendering on the page.",
            "objects": notion_objects,
        },

        # =====================================================================
        "agent_working_context": {
            "mission": "Exact-name census of every public appearance of Zazie Productions and Zazie Kanwar-Torge — backlinks, media features, stream credits, engine indexes, mirror syndication and archival records. Every link tier-ranked (A-D), status-checked and colour-coded.",
            "standing_jobs": [
                "New user-submitted links -> dated registry/user_submitted_*/ pass (submission ledger + duplicate map + access log) + curated master_index.csv row -> ingest -> project pass -> both PDFs -> bump every count.",
                "New project to curate -> exactly one row in registry/project_sections/projects.csv -> rebuild step 2.",
                "Link decay / re-verification -> reverify ledger in the pass dir; never edit old ledgers in place.",
                "Anything that changes counts -> regenerate steps 1-4 and update root README + agent/AGENT_MEMORY.md in the same session.",
                "Keep the Notion bridge in sync -> refresh the hub page's Where things stand table and Open loops list with the as-of date; update registry/notion_bridge/notion_object_map.csv on any object/property change.",
            ],
            "open_loops": [
                {"id": "L-001", "loop": "24/7 personal-agent stack (OpenClaw deploy kit, GitHub Actions cron workers, monitoring/heartbeats)", "since": "2026-09-21"},
                {"id": "L-003", "loop": "Adjacent leads unopened: USL24-01..03 (Castro/Pocket Casts/Overcast show pages of Black Mountain College Radio) + USL15-01..04 (Kinorium titles) — open each; record only if the exact name renders", "since": "2026-09-24"},
                {"id": "L-004", "loop": "Master Directory contents grid paints every chip one row low (toc_extra offsets in build_master_directory_pdf.py)", "since": "2026-09-24"},
                {"id": "L-005", "loop": "Latent: harvest_csv status test 'verified' in live matches 'unverified' — 0 records affected today", "since": "2026-09-24"},
                {"id": "L-006", "loop": "Page-map caches only re-measured when absent — delete data/master/.pdf_pagemap.json + .annex_pagemap.json before final builds", "since": "2026-09-24"},
            ],
            "pitfalls_for_agents": [
                "Never edit the PDFs by hand — regenerate (steps 1-4 in scripts/).",
                "Never invent links. Every URL enters through a pass ledger with evidence + access log. Tier D is quarantined.",
                "Projects are curated, never guessed — membership must trace to one rule in projects.csv.",
                "Counts live in three places (data files, root README, agent/AGENT_MEMORY.md) — change one, change all, same session.",
                "Memory is never the source of truth — when agent/AGENT_MEMORY.md and data/ disagree, data/ wins.",
                "Registry column names decide what becomes a record: harvest_csv turns every URL in URL/url/ResultURL/CanonicalURL/Link/link/listen_url/url_or_asset/ArchiveLink/discogs/DuplicateURLs/backlink columns into a census record. Leads go in LeadURL, no-count probes in ProbeURL.",
                "Words that auto-quarantine: a record whose merged notes contain LOWTRUST/SEO-POISON/DOORWAY/SCRAPE-CLONE/PARASITE/PIRATE/AUTO-GENER/FABRICATED/SPAM/HIJACK/SYNDICAT in their first 200 chars is filed Tier D.",
                "Derived outputs under data/ must be listed in DERIVED_OUTPUTS in ingest_all_links.py.",
                "Always run inside .venv (python3 -m venv .venv && ./.venv/bin/pip install pymupdf reportlab) — the ingest hard-fails without pymupdf (L-007).",
            ],
            "rebuild_commands": [
                "python3 -m venv .venv && ./.venv/bin/pip install pymupdf reportlab",
                "./.venv/bin/python scripts/ingest_all_links.py",
                "./.venv/bin/python scripts/build_project_sections.py --report",
                "./.venv/bin/python scripts/build_master_directory_pdf.py",
                "./.venv/bin/python scripts/build_research_annex_pdf.py",
                "./.venv/bin/python scripts/build_agent_context_json.py",
            ],
        },

        # =====================================================================
        "repository_map": {
            "data_flow": "sources/ (raw inputs) -> registry/ (per-pass evidence) -> scripts/ (build) -> data/master/ (canonical) -> root PDFs (reading editions)",
            "key_files": {
                "data/master/consolidated_directory.json": "755 records + 73 engine endpoints (source of truth)",
                "data/master/master_index.csv": "canonical index, one row per URL (635 rows)",
                "data/master/project_clusters.json": "124 curated projects + their links, roles and page-ready sections",
                "data/master/listen_links.csv": "61 compilation appearances",
                "data/master/register_link_map.csv": "2026 Accomplishment Register entries -> public links",
                "registry/magazine_zine_features/feature_directory.json": "19 editorial features with evidence excerpts",
                "registry/project_sections/projects.csv": "THE PROJECT REGISTER — one row per project + match rules",
                "registry/web_presence_expansion/entity_map.csv": "external database identities (IMDb/TMDB/MusicBrainz/Discogs/GitHub...)",
                "registry/notion_bridge/notion_object_map.csv": "Notion object -> repo counterpart map",
                "agent/AGENT_MEMORY.md": "agent working memory — read first every session",
                "Zazie_Master_Directory_COLOUR_CODED.pdf": "reading edition: 755 links, 102 project sections, 14 media-type sections",
                "Zazie_Research_Annex_COLOUR_CODED.pdf": "research record: 17 sections + appendix",
            },
        },
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    # ---- LU Markdown export -------------------------------------------------
    md = build_markdown(doc, entries, project_list, feature_list,
                        compilations, register, identities, by_tier,
                        by_status, by_category, by_host)
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md)

    size_kb = OUT.stat().st_size / 1024
    md_kb = OUT_MD.stat().st_size / 1024
    print(f"Wrote {OUT.relative_to(ROOT)} ({size_kb:,.0f} KB)")
    print(f"Wrote {OUT_MD.relative_to(ROOT)} ({md_kb:,.0f} KB)")
    print(f"  entries: {len(entries)}  memories: {len(memories)}  "
          f"projects: {len(project_list)}  features: {len(feature_list)}  "
          f"compilations: {len(compilations)}  register links: {len(register)}  "
          f"endpoints: {len(endpoints)}  identities: {len(identities)}")
    return 0


def build_markdown(doc, entries, projects, features, compilations, register,
                   identities, by_tier, by_status, by_category, by_host):
    """LU Markdown export: readable summary of the same context."""
    stats = doc["statistics"]
    lines = []
    lines.append("# Zazie Productions — Mentions Census & Artist Context")
    lines.append("")
    lines.append(f"> LU Markdown export · generated {doc['generated']} · "
                 "JSON twin: `zazie_mentions_context.json` (top-level `entries` + `memories` arrays)")
    lines.append("")
    lines.append("## Who is Zazie Productions")
    lines.append("")
    lines.append(
        "**Zazie Productions** is the project alias of **Zazie Kanwar-Torge**, an "
        "Asheville, North Carolina-based experimental musician, composer, sound designer, "
        "filmmaker and radio artist. Contact: zaziediya@gmail.com. Official channels: "
        "[zazieproductions.bandcamp.com](https://zazieproductions.bandcamp.com), "
        "[github.com/zazieproductions](https://github.com/zazieproductions) "
        "(Zazie Productions LLC), [substack.com/@zazieproductions](https://substack.com/@zazieproductions)."
    )
    lines.append("")
    lines.append(
        "A 2020 Pulitzer Center 'Local Letters for Global Change' finalist (written while a "
        "student at Francine Delany New School), they later became a go-to composer for "
        "psychological horror (BillboardWire profile, 2026-06-12). Their work spans experimental "
        "music releases on Bandcamp and netlabels, a commissioned radio piece for the Black "
        "Mountain College Museum + Arts Center (BMC Radio Art, 2021), and stop-motion filmmaking "
        "— the 5-minute short **PHANTOM REQUIEM** (2024), written, directed, composed and produced "
        "by them, won a Jury Special Mention at Winter Screenings 2024 and toured internationally "
        "in programmes such as Films for Freedom (Film-Makers' Cooperative / Canyon Cinema, 2025)."
    )
    lines.append("")
    lines.append("**Disciplines:** experimental/electronic music composition and production · "
                 "film scoring & sound design (psychological horror) · stop-motion filmmaking "
                 "(writer/director/composer/producer) · radio art / commissioned broadcast work · "
                 "writing (Pulitzer Center finalist letter, 2020)")
    lines.append("")
    lines.append("**Identity split:** IMDb person nm17333332 is 'Zazie Kanwar-Torge' while TMDB "
                 "person 5112050, MusicBrainz artist b610b4cb-87da-44d7-a262-2bd65fb8098c and "
                 "Discogs artist 11354435 are 'Zazie Productions'. No Wikidata item exists for "
                 "either name (checked 2026-09-05).")
    lines.append("")
    lines.append("## Census at a glance")
    lines.append("")
    lines.append(f"- **{stats['total_mentions']}** catalogued public exact-name appearances "
                 f"(ranked 1–755; rank 1 = strongest evidence)")
    lines.append(f"- **{stats['curated_projects']}** curated projects "
                 f"({stats['multi_link_projects']} multi-link + {stats['single_link_projects']} single-link), "
                 f"{stats['links_in_projects']} links in projects, {stats['links_with_no_project']} links with no project")
    lines.append(f"- **{stats['compilation_appearances']}** compilation appearances · "
                 f"**{stats['magazine_zine_features']}** magazine/zine features · "
                 f"**{stats['accomplishment_register_links']}** Accomplishment Register links · "
                 f"**{stats['engine_endpoints']}** engine endpoints")
    lines.append(f"- Date span: {stats['date_span']['earliest']} → {stats['date_span']['latest']} "
                 f"({stats['date_span']['dated_records']} dated records)")
    lines.append("")
    lines.append("### By trust tier")
    lines.append("")
    lines.append("| Tier | Count | Meaning |")
    lines.append("|---|---|---|")
    lines.append(f"| A | {by_tier.get('A', 0)} | Strongest evidence — verified exact-name appearance |")
    lines.append(f"| B | {by_tier.get('B', 0)} | Solid, well-supported |")
    lines.append(f"| C | {by_tier.get('C', 0)} | Partial or thinner support |")
    lines.append(f"| D | {by_tier.get('D', 0)} | Low-trust — quarantined, do not cite |")
    lines.append("")
    lines.append("### By category")
    lines.append("")
    for cat, n in by_category.most_common():
        lines.append(f"- {n} — {cat}")
    lines.append("")
    lines.append("### By status")
    lines.append("")
    for st, n in by_status.most_common():
        lines.append(f"- {n} — {st}")
    lines.append("")
    lines.append("### Top hosts")
    lines.append("")
    for host, n in by_host.most_common(15):
        lines.append(f"- {n} — {host}")
    lines.append("")
    lines.append("## Tier A mentions (strongest evidence)")
    lines.append("")
    tier_a = [e for e in entries if e["tier"] == "A"]
    for e in tier_a:
        title = (e["title"] or e["url"])[:100]
        lines.append(f"- #{e['rank']} [{e['host']}] {title} — {e['url']}")
    lines.append("")
    lines.append("## Curated projects (124)")
    lines.append("")
    lines.append("| Project | Kind | Year | Links | Artist role |")
    lines.append("|---|---|---|---|---|")
    for p in projects:
        role = (p["artist_role"] or "").replace("|", "/")[:80]
        lines.append(f"| {p['name']} | {p['kind']} | {p['year']} | {p['link_count']} | {role} |")
    lines.append("")
    lines.append("## Magazine & zine features (19)")
    lines.append("")
    for f in features:
        lines.append(f"- **{f.get('publication_or_zine_name')}** — {f.get('article_title')} "
                     f"({f.get('publication_date_and_issue')}, {f.get('author_interviewer_editor_credit')}) "
                     f"[{f.get('editorial_relevance_tier')}] — {f.get('public_canonical_url')}")
    lines.append("")
    lines.append("## External identities")
    lines.append("")
    for i in identities:
        lines.append(f"- **{i['system']}** — {i['entity_name']} ({i['identifier']}) — {i['url']} "
                     f"[{i['status']}]")
    lines.append("")
    lines.append("## Methodology")
    lines.append("")
    lines.append(
        "Exact-name census: every public appearance of 'Zazie Productions' or 'Zazie Kanwar-Torge' "
        "(exact string, in quotes) found through documented search-engine passes, registry research "
        "and user-submitted intake. Baseline 2026-09-05, extended through 2026-09-24. A link enters "
        "only when the exact name is seen rendering on the page. Tier D is quarantined low-trust/spam "
        "— evidence of contamination only, never cite as coverage. This inventory does not prove "
        "that no other coverage exists."
    )
    lines.append("")
    lines.append("## Agent working context")
    lines.append("")
    lines.append(
        "Mission: exact-name census of every public appearance of Zazie Productions and Zazie "
        "Kanwar-Torge — backlinks, media features, stream credits, engine indexes, mirror "
        "syndication and archival records. Every link tier-ranked (A–D), status-checked and "
        "colour-coded. Standing jobs, open loops (L-001, L-003–L-006), pitfalls and rebuild "
        "commands live in the JSON `memories` array and `agent/AGENT_MEMORY.md`."
    )
    lines.append("")
    lines.append("## Full data")
    lines.append("")
    lines.append(
        "All 755 entries with full evidence notes, all 124 projects with per-link roles, all "
        "compilation appearances, register links and engine endpoints: see "
        "`zazie_mentions_context.json` — top-level `entries` (census) and `memories` (context) "
        "arrays. Regenerate with `scripts/build_agent_context_json.py` after any census change."
    )
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
