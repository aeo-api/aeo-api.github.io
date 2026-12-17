---
title: "AI overview tracker: track Google AI Overviews for your brand with an API"
seoTitle: "AI overview tracking: a Google AI Overviews API guide"
description: "AI overview tracking with an API: what Google documents about AI Overviews and AI Mode, and how to read mention rate and cited pages from AEO API."
pubDate: 2026-12-17
---

An AI overview tracker has one job: a way to ask Google the questions your customers ask, see whether an AI Overview appears, and check whether it names your brand or links to your pages. That is what people mean when they search for a Google AI Overviews API. Google's documentation covers how sites appear in these features and where Search Console reports them. It does not describe a call that returns the overview for a query.

This post covers what Google documents, then shows AI overview tracking with AEO API: save a question, collect the overview, and read the mention rate and the pages the overview links to.

## What Google documents about AI Overviews and AI Mode

Google's Search Central guide for [website owners on generative AI features in Google Search](https://developers.google.com/search/docs/appearance/ai-features) names AI Overviews and AI Mode as examples of generative AI features in Google Search. It says these features are rooted in Google's core Search ranking and quality systems, and that the best practices for SEO continue to be relevant.

The same page describes how a response is built. Google uses retrieval-augmented generation, which relies on core Search ranking systems to retrieve pages from the Search index. The response shows clickable links to web pages that support the information in it. Google also describes query fan-out, a set of related queries the model generates to fetch more search results.

For a page to be eligible, Google lists two conditions. The page must be indexed and eligible to be shown in Google Search with a snippet. The site must also be included in Search generative AI features in Search Console. Google adds that indexing and serving are not guaranteed.

For measurement, the page says you can use Search Console to see how people find your content through AI Overviews and AI Mode. It points to the Generative AI performance report and the Insights report. Search Console tells you how your own site performed. It does not tell you what an overview said about you or your competitors for a question you chose, and it does not show answers for questions that sent no one to your site.

## What an AI overview tracker has to collect

A useful Google AI Overviews API for brand work returns three things for each saved question:

- Whether an overview appeared. Google decides when to show one, so the same question can produce an overview on one run and plain results on the next.
- Whether the overview mentions your brand, and how that compares with competitors.
- The pages the overview links to.

Because overviews come and go, a rate without a count is hard to read. AEO API returns `mention_rate` next to `coverage.valid_answers`, the number of overviews the rate is based on.

## How AEO API covers Google AI Overviews

AEO API's page on [Google AI Overviews tracking](https://aeoapi.dev/ai-visibility/google-ai-overviews) states that Google AI Overviews are enabled per account. The first step is to ask your account which sources it can collect. Call `GET /v2/account` with `view=sources` and a key that has `account:read`. This read uses zero credits.

```bash
export AEO_API_BASE_URL="https://api.aeoapi.dev"

curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "view=sources"
```

Read `data.capabilities`. Each row is a `platform` and `mode` pair. Use a pair only when `available` is `true`. For AI Overviews the pair is `platform=google` with `mode=ai_overview`. If the row is not available on your account, read `reason`, or write to [AEO API support](https://aeoapi.dev/contact).

## Save a question and collect the overview

Create a brand with the question you want to track. `POST /v2/brands` saves each text in `prompts` and returns the brand ID in `data.id` and the prompt IDs in `data.prompt_ids`. The key needs `brands:write` and `prompts:write`.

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

Then start a collection run with `POST /v2/runs`. The `collect` workflow uses credits up to the `max_units` limit in the request, so set that to the most you want to spend. This body assumes you exported `BRAND_ID`, `PROMPT_ID` from the brand response. Set `BRAND_REQUEST_KEY` and `COLLECTION_REQUEST_KEY` to a new value for each brand and each run, and resend the same key and body if you retry.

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
  "market": {"country": "US", "city": "Chicago", "language": "en"},
  "sources": [{"platform": "google", "mode": "ai_overview"}],
  "max_units": 30
}
JSON
```

Poll `GET /v2/runs/{run_id}` with the returned `data.id`, including its `job:` prefix, until `data.state` is `completed`. The run key needs `collections:write` and `collections:read`.

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/runs/$RUN_ID" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

## Read mention rate for AI Overviews

Reads use no credits and need a key with `analytics:read`. Set `START_AT` and `END_AT` to RFC 3339 timestamps that bracket the collection.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=google" \
  --data-urlencode "mode=ai_overview"
```

Each item in `data` carries `mention_rate` and `coverage.valid_answers`. If a search returned no overview, there is no answer to measure for that run, so report the valid answer count with every rate. If `data` is empty or the rate is `null`, there is no rate to report for that selection. Check that the brand and time window match the collection.

The same call in Python:

```python
import os
import requests

base = os.environ["AEO_API_BASE_URL"]
resp = requests.get(
    f"{base}/v2/analytics/visibility",
    headers={"Authorization": f"Bearer {os.environ['AEO_API_KEY']}"},
    params={
        "brand_id": os.environ["BRAND_ID"],
        "start_at": os.environ["START_AT"],
        "end_at": os.environ["END_AT"],
        "platform": "google",
        "mode": "ai_overview",
    },
    timeout=30,
)
resp.raise_for_status()
for item in resp.json()["data"]:
    print(item["mention_rate"], item["coverage"]["valid_answers"])
```

## List the pages AI Overviews link to

For Google AI Overviews citations, call the same endpoint with `dataset=citations` and `ai_search=google_ai_overviews`. The response lists the pages the collected overviews link to, which you can compare against your own URLs and your competitors'. Set `MONTH` to the month to read, in `YYYY-MM` form, for example `2026-12`.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/citations" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "month=$MONTH" \
  --data-urlencode "ai_search=google_ai_overviews"
```

## AI Mode tracking

Google's own page treats AI Overviews and AI Mode as separate features. AEO API does the same. Its engine page says AI Mode is collected as a separate source with `mode=ai_mode` under `platform=google`, and that Google AI Overviews and Google AI Mode are both enabled per account. Keep the two in separate series. A change in one tells you nothing about the other. If your `view=sources` response lists `ai_mode` as available, run the same steps with that mode. If it does not, your account cannot collect AI Mode yet.

## Limits to plan for

- Google AI Overviews are enabled per account. Check `view=sources` before you build a report that depends on them.
- A question with no overview on a given run produces no answer. Always report `coverage.valid_answers` with `mention_rate`.
- Collection runs spend credits up to `max_units`. Reads of analytics data and the account use none.
- AEO API measures what the overviews say about your brand and which pages they link to. It does not change what Google shows. Search Console remains the source for your own clicks and impressions from AI features.

To start, call `GET /v2/account` with `view=sources` and confirm that `google` with `ai_overview` is available. The full endpoint list is in the [API reference](https://aeoapi.dev/docs/api-reference).
