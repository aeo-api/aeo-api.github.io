---
title: "How to track brand mentions in AI search with the AEO API"
seoTitle: "Track Brand Mentions in AI Search: AI Citation Tracking"
description: "AI search monitoring with the AEO API: save the questions buyers ask, collect AI answers, read your mention rate and see which pages the answers cite."
pubDate: 2026-12-17
---

Someone asks an AI engine for a plumber in Chicago, or for the best tool in your category. The answer names a few businesses and links to a few pages. You want to know two things. Is your brand in that answer, and which pages did the engine cite to write it?

You can ask the engine by hand, but the answer changes from one day to the next, so a single check tells you little. AI search monitoring means asking the same questions on a repeating basis and counting. This post walks through AI citation tracking and brand mention tracking with the AEO API: create a brand, collect answers, read the visibility result, list the cited pages, and put the collection on a schedule.

## Terms the API uses

The docs use six terms you will see in every request.

| Term | What it means in the API |
| --- | --- |
| Brand | The business you track. It has a name, domains, category IDs and markets. You create it with `POST /v2/brands`. |
| Prompt | A saved question, such as which plumber to hire in Chicago. The response returns a prompt ID for each one. |
| Collection | A run with `workflow` set to `collect`. It asks saved prompts of a source and stores each answer with its question, market and time. |
| Source | A pair of `platform` and `mode` values, such as `chatgpt` with `api_web`. |
| Visibility | The share of valid answers that mention your brand, returned as `mention_rate`. |
| Citation | A page URL that an answer cites. The `citations` dataset counts the answers that cite each URL. |

## Set up the key and the base URL

REST calls go to `https://api.aeoapi.dev`. Send your key as a bearer token in the `Authorization` header, and keep it on your server. Do not ship it in browser code. If you do not have an account yet, the [getting started guide](https://aeoapi.dev/docs/getting-started) explains how to request an invitation.

```bash
export AEO_API_BASE_URL="https://api.aeoapi.dev"
export AEO_API_KEY
```

Check which sources your account can collect before you pick one. This read uses no credits.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "view=sources"
```

Read `data.capabilities`. Use a `platform` and `mode` pair only when its `available` field is `true`. Some sources are enabled per account. Claude collection is not available today, so leave it out of a plan until your account lists it. The [source coverage guide](https://aeoapi.dev/docs/source-coverage) lists the fields.

## Call 1: create a brand with prompts

`POST /v2/brands` saves the brand and each string in `prompts` as a prompt. The response returns the brand ID in `data.id` and the prompt IDs in `data.prompt_ids`.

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

The key needs `brands:write` and `prompts:write`. Set `BRAND_REQUEST_KEY` to a new value for each new brand. If you retry the request, send the same key and the same body.

## Call 2: collect answers

A collection request names the brand, the prompt IDs, a market, a source and a credit cap. `max_units` is the most credits you authorize for the request. The `collect` workflow can use credits up to that limit.

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/runs" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $COLLECTION_REQUEST_KEY" \
  --output run-response.json \
  --data-binary @- <<JSON
{
  "workflow": "collect",
  "brand_id": "$BRAND_ID",
  "prompt_ids": ["$PROMPT_ID"],
  "market": {"country": "US", "language": "en"},
  "sources": [{"platform": "chatgpt", "mode": "api_web"}],
  "max_units": 30
}
JSON
```

Set `BRAND_ID` and `PROMPT_ID` from the first response. The key needs `collections:write`, and the request needs an editor, owner or service role. The run is asynchronous. The accepted response includes `data.id` and `data.poll_url`.

## Call 3: read the run

Send `GET /v2/runs/{run_id}` with the returned `data.id`, including its `job:` prefix, or follow `data.poll_url`.

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/runs/$RUN_ID" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

Wait between requests and repeat until `data.state` is `completed`, `partial`, `failed` or `cancelled`. When it is `completed`, `data.result` holds the accepted and failed counts and the observation IDs. Keep a `partial` result separate from completed collections. If the state is `failed` or `cancelled`, read `data.error` before you retry. Polling needs `collections:read`.

The Python and Node SDKs wrap the same operations. This is the collection call in Python, with a client opened from the key and base URL:

```python
import os
from aeo_sdk import AeoClient

with AeoClient(os.environ["AEO_API_KEY"], base_url=os.environ["AEO_API_BASE_URL"]) as client:
    response = client.v2_post_runs(
        body={
            "workflow": "collect",
            "brand_id": os.environ["BRAND_ID"],
            "prompt_ids": [os.environ["PROMPT_ID"]],
            "market": {"country": "US", "language": "en"},
            "sources": [{"platform": "chatgpt", "mode": "api_web"}],
            "max_units": 30,
        },
    )
    print(response.body)
```

And in Node:

```js
import { AeoClient } from "@aeoapi/aeo-sdk";

const client = new AeoClient(process.env.AEO_API_KEY, { baseUrl: "https://api.aeoapi.dev" });

const run = await client.v2PostRuns({
  workflow: "collect",
  brand_id: process.env.BRAND_ID,
  prompt_ids: [process.env.PROMPT_ID],
  market: { country: "US", language: "en" },
  sources: [{ platform: "chatgpt", mode: "api_web" }],
  max_units: 30,
});
console.log(run.body);
```

The SDK setup steps are in the [Python SDK guide](https://aeoapi.dev/docs/sdks/python) and the [TypeScript SDK guide](https://aeoapi.dev/docs/sdks/typescript).

## Read your brand visibility

Once the run completes, read the result with `GET /v2/analytics/visibility`. Pass the brand ID and a time window as RFC 3339 timestamps that bracket the collection. The key needs `analytics:read` and access to the brand.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=2026-12-01T00:00:00Z" \
  --data-urlencode "end_at=2027-01-01T00:00:00Z" \
  --data-urlencode "group_by=date"
```

Each item in `data` has `mention_rate`, `coverage.valid_answers`, `platform` and `mode`. The contract's example response also shows `share_of_voice`, `owned_citation_rate` and `visibility_score`. Read `mention_rate` next to `coverage.valid_answers`, because a rate from three answers means less than a rate from thirty. If `data` is empty or the rate is `null`, there is no rate for that selection, so check that the brand and window match the collection. `platform` and `mode` filters narrow the read to one source.

## See which pages the answers cite

Citation tracking uses the same endpoint with a different dataset. `citations` lists the page URLs that answers cite for the brand, most cited first.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/citations" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "month=2026-12" \
  --data-urlencode "limit=50"
```

`data.urls` holds each page's `url`, `domain` and `citing_answers`, the number of answers that cite it. The list counts only valid answers whose saved evidence can still be displayed and only `http` and `https` URLs. `meta.rights_filtered` is `true` when some answers were left out for that reason. To read the next page, send `next_offset` as `offset`. When `next_offset` is `null`, you have the last page.

The `missing_brand` dataset reads answers that do not mention your brand and returns the pages they cite. Add a `page_id` to see the answers behind one page. The [citation analysis guide](https://aeoapi.dev/docs/guides/citation-analysis) covers both.

In Python, the same read is one call:

```python
import os
from aeo_sdk import AeoClient

with AeoClient(os.environ["AEO_API_KEY"], base_url=os.environ["AEO_API_BASE_URL"]) as client:
    response = client.v2_get_analytics_dataset(
        "citations",
        brand_id=os.environ["BRAND_ID"],
        month="2026-12",
        limit=50,
    )
    for page in response.body["data"]["urls"]:
        print(page["citing_answers"], page["url"])
```

## Repeat the measurement on a schedule

One answer is a sample. To track change, collect on a repeating basis. A brand can hold named collection schedules. Send them with `PATCH /v2/brands/{brand_id}` and `section` set to `schedule` and `kind` set to `collection`.

```bash
curl --fail-with-body --request PATCH "$AEO_API_BASE_URL/v2/brands/$BRAND_ID" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $SCHEDULE_REQUEST_KEY" \
  --data-binary @- <<JSON
{
  "section": "schedule",
  "kind": "collection",
  "schedules": [{
    "id": "$SCHEDULE_ID",
    "enabled": true,
    "cadence_days": 1,
    "market": {"country": "US", "language": "en"},
    "prompt_ids": ["$PROMPT_ID"],
    "source": {"platform": "chatgpt", "mode": "api_web"},
    "max_units_per_run": 30
  }]
}
JSON
```

The call needs a key with `collections:write` and an editor, owner or service role. Set `SCHEDULE_REQUEST_KEY` to a new value for each change, and set `SCHEDULE_ID` to a UUID for this schedule. Schedules you leave out of the request stay unchanged. `cadence_days` accepts 1, 3, 7, 14 or 30, and API modes require 1. `max_units_per_run` caps the credits for each run. Once the schedule has been collecting for a while, `GET /v2/reports` with `view=compare`, `from_month` and `to_month` returns the change in mention rate between two months.

## Limits and credits

- Reads use no credits. The analytics datasets and the account views are marked `billable: false` in the [v2 OpenAPI contract](https://aeoapi.dev/specs/v2.openapi.json).
- Collection uses credits, priced per delivered answer. ChatGPT API answers cost 20 credits, or 30 with web search. Gemini API answers cost 15, Gemini website answers 10, Grok and Brave Ask 8, and other collection options 3. The [source coverage guide](https://aeoapi.dev/docs/source-coverage) holds the current table.
- `max_units` and `max_units_per_run` are your spending caps. Read `GET /v2/account?view=usage` for `remaining_units` before you set one.
- A source returns a rate only from valid answers. Slots that fail or produce no usable answer are not valid answers, so check `coverage.valid_answers` before you compare two periods.
- The citations dataset reads one month at a time and accepts `month` as `YYYY-MM`. A month outside your plan history returns HTTP 422.

Next call: send `GET /v2/account?view=sources`, pick one available pair, and run the three calls above with one prompt. The [API reference](https://aeoapi.dev/docs/api-reference) lists every field.
