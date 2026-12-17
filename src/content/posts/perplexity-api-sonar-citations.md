---
title: "Perplexity API and Sonar citations: what comes back and what to track for a brand"
seoTitle: "Perplexity API: Sonar citations and brand tracking"
description: "Perplexity API guide: how the Sonar API returns citations and search results, how the app differs, and how to track brand mentions and cited URLs over time."
pubDate: 2026-12-17
---

A search for the Perplexity API usually means one of two things. You want to put Perplexity answers inside your own product, or you want to know what Perplexity says about your brand and which pages it cites. Those are different jobs. The Perplexity Sonar API does the first. It returns an answer and its sources for a question you send it, and it does not keep history for you or compare one week with the next.

This post covers what Perplexity documents about the Sonar API and its citations, how its API differs from the Perplexity app, and why there is no rank list to follow the way there is for a search results page. Then it shows how to track Perplexity answers for a brand with AEO API.

## What the Perplexity Sonar API is

Sonar is Perplexity's chat completions interface. Per Perplexity's [Sonar migration page](https://docs.perplexity.ai/docs/agent-api/migrate-from-sonar/overview), you send `POST https://api.perplexity.ai/chat/completions` (documented as the same as `POST /v1/sonar`) with a `messages` array, and the response returns `choices`. Requests carry two headers:

```
Authorization: Bearer $PERPLEXITY_API_KEY
Content-Type: application/json
```

The body names a `model`, such as `sonar`, and a list of messages, each with a `role` and `content`:

```bash
curl https://api.perplexity.ai/chat/completions \
  -H "Authorization: Bearer $PERPLEXITY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "sonar",
    "messages": [
      {"role": "user", "content": "What should homeowners compare when choosing a plumber?"}
    ]
  }'
```

The same [migration page](https://docs.perplexity.ai/docs/agent-api/migrate-from-sonar/overview) says Sonar Chat Completions support ended on September 27, 2026. Synchronous and streaming requests keep working and are being reformulated as Agent API requests, rolling out gradually by model. Asynchronous Sonar requests are not reformulated and are no longer supported. For new work, Perplexity points to the Agent API.

## How citations and search results come back

A Sonar response has these top-level fields, listed on Perplexity's [migration overview](https://docs.perplexity.ai/docs/agent-api/migrate-from-sonar/overview): `id`, `created`, `model`, `object`, `choices`, `citations` and `search_results`.

The answer text is in `choices[0].message.content`. The sources arrive twice, in two shapes:

| Field | What the docs say it holds |
| --- | --- |
| `citations` | A list of URLs. |
| `search_results` | A list of results, each with `title`, `url`, `date`, `last_updated`, `snippet`, `source` and `place_metadata`. |

The Agent API changes the shape. Its endpoint is `POST https://api.perplexity.ai/v1/agent`, which takes an `input` and an `effort` level and returns an `output` array with one item per step. Sources are in a `search_results` item whose `results` list has `id`, `title`, `url`, `snippet`, `date`, `last_updated` and `source`. The documented example response has no top-level `citations` field, so code written against Sonar needs to read `search_results` instead.

```bash
curl https://api.perplexity.ai/v1/agent \
  -H "Authorization: Bearer $PERPLEXITY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"effort": "fast", "input": "What should homeowners compare when choosing a plumber?"}'
```

Perplexity also documents that the Agent API does not accept Sonar model ids. A request with `"model": "sonar"` returns a 400 error. To keep the Sonar model, send `"model": "perplexity/sonar"` with the `web_search` tool.

## How the API differs from the Perplexity app

If you test a question in the app and then send it to the API, expect different answers. Perplexity's [FAQ](https://docs.perplexity.ai/docs/resources/faq) says the API and the web interface share search infrastructure, but their tools, configuration and models differ. It gives two reasons: the API uses the same search system as the app with differences in configuration, and the underlying model might differ between the API and the app for a given query.

That has a practical meaning for brand work. An API call tells you what the API returned. It does not tell you what a person typing the same question into Perplexity read. If you report on what customers see, collect the answer from the website experience, not only from the API.

## Why a Perplexity rank tracker has nothing to rank

A search results page has numbered positions, and a rank tracker follows your page between them. A Perplexity answer is text with numbered sources. None of the documented response fields holds a position for your page.

So a Perplexity rank tracker has no list to follow. Measure these instead:

- Brand mentions: in what share of answers to your saved questions does the brand name appear.
- Cited URLs: which pages Perplexity lists as sources, and how many answers cite each one.
- Owned citations: how many of those sources are pages on your own domains.
- Change over time: the same questions, same market, collected on a schedule, compared month to month.

Change over time is the number to report, because a single answer can differ on the next run.

You can build this yourself on the Sonar or Agent API by saving every response and counting. The hard parts are keeping the question set and market constant, parsing the sources out of each response shape, and remembering the API answer is not always the app answer. That is the work AEO API does.

## Track Perplexity answers for a brand with AEO API

AEO API sends your saved questions to Perplexity, stores each answer with its cited URLs, and reports mentions and citations through analytics datasets. In API requests, the engine is `platform=perplexity` and the experience is `mode=ui_normal`, which collects the Perplexity website answer.

Perplexity availability is per account. Check your account first, with a key that has `account:read`. This read uses zero credits.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  --data-urlencode "view=sources" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

Read `data.capabilities` and look for the `perplexity` and `ui_normal` pair. Use it only when `available` is `true`. If it is `false`, `reason` gives the current restriction. If the pair is not enabled for your account, [contact AEO API](https://aeoapi.dev/contact) to confirm Perplexity for your plan. The [source coverage guide](https://aeoapi.dev/docs/source-coverage) has the details.

With the pair available, the flow is the [three-call quickstart](https://aeoapi.dev/docs/three-call-quickstart). Create a brand with `POST /v2/brands`, passing your `domains`, `markets` and the `prompts` you want tracked. Send an `Idempotency-Key` header on both writes. If you retry a write, send the same key and the same body.

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/brands" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $BRAND_REQUEST_KEY" \
  --output brand-response.json \
  --data-binary @- <<'JSON'
{
  "name": "Example Plumbing",
  "domains": ["example.com"],
  "category_ids": ["gcid:plumber"],
  "markets": [{"country": "US", "city": "Chicago", "language": "en"}],
  "prompts": ["What should homeowners compare when choosing a plumber in Chicago?"]
}
JSON
```

The response returns the brand ID in `data.id` and the prompt IDs in `data.prompt_ids`. Start a collection run with `POST /v2/runs`, with `"workflow": "collect"`, a `sources` entry for Perplexity and a `max_units` credit cap. Put the IDs from the brand response in `collection.json`:

```json
{
  "workflow": "collect",
  "brand_id": "$BRAND_ID",
  "prompt_ids": ["$PROMPT_ID"],
  "market": {"country": "US", "city": "Chicago", "language": "en"},
  "sources": [{"platform": "perplexity", "mode": "ui_normal"}],
  "max_units": 3
}
```

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/runs" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $COLLECTION_REQUEST_KEY" \
  --data-binary @collection.json \
  --output run-response.json
```

Then read the run with `GET /v2/runs/{run_id}` until `data.state` is `completed`, `partial`, `failed` or `cancelled`.

Once answers are stored, read the pages Perplexity cited. This request needs a key with `analytics:read`, and read requests use no credits:

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/citations" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "month=2026-11" \
  --data-urlencode "engine=perplexity" \
  --data-urlencode "limit=50"
```

Each item in `data.urls` has the `url`, its `domain` and `citing_answers`. Send `offset` set to `next_offset` to read the next page. When `next_offset` is `null`, you have the last page.

For the mention figure, read the `visibility` dataset for the same platform and mode:

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=2026-11-01T00:00:00Z" \
  --data-urlencode "end_at=2026-12-01T00:00:00Z" \
  --data-urlencode "platform=perplexity" \
  --data-urlencode "mode=ui_normal"
```

`mention_rate` is the share of valid answers that mention the brand. Report it next to `coverage.valid_answers`, the number of answers behind the figure. `owned_citation_rate` is the share of answers that cite a page on one of your verified domains. The base URL is `https://api.aeoapi.dev`, and every request sends the key in an `Authorization: Bearer` header.

A small Python script keeps the monthly number:

```python
import os
import requests

base = os.environ["AEO_API_BASE_URL"]
headers = {"Authorization": "Bearer " + os.environ["AEO_API_KEY"]}

response = requests.get(
    base + "/v2/analytics/visibility",
    headers=headers,
    params={
        "brand_id": os.environ["BRAND_ID"],
        "start_at": "2026-11-01T00:00:00Z",
        "end_at": "2026-12-01T00:00:00Z",
        "platform": "perplexity",
        "mode": "ui_normal",
    },
    timeout=30,
)
response.raise_for_status()
print(response.json()["data"])
```

Run the same month again after you edit a page, and compare `citing_answers` for that URL. The `citation_growth` dataset compares two months directly. When a competitor appears in an answer and your brand does not, the `citation_gaps` dataset lists the third-party pages cited in those answers. The [citation analysis guide](https://aeoapi.dev/docs/guides/citation-analysis) walks through it.

## Limits and caveats

- Perplexity is not enabled on every account. Check `view=sources` before you plan around it.
- Results can vary by country. Set `market.country` and `market.language` on each collection run and compare markets as separate series.
- AEO API tracking is not the Perplexity API. It measures what Perplexity says about your brand. It does not give you Perplexity answers to embed in your own app.
- Do not mix modes in one series. A website answer and an API answer to the same question can differ, as Perplexity's own FAQ says.
- The Sonar response fields above come from Perplexity's current docs, which now describe Sonar as being replaced by the Agent API. Check the [Perplexity docs](https://docs.perplexity.ai) before you parse them in production.

Next call to make: `GET /v2/account` with `view=sources`, then look for the Perplexity row. The [Perplexity engine page](https://aeoapi.dev/ai-visibility/perplexity) lists what is collected, and the [API reference](https://aeoapi.dev/docs/api-reference) has every endpoint above.
