---
title: "Brave Search API and Brave AI answers: what the API returns and how to track citations"
seoTitle: "Brave Search API: AI answers, auth and citation tracking"
description: "What the Brave Search API and its Answers endpoint offer, how the key works, and how to read Brave AI citations and submit updated pages with AEO API."
pubDate: 2026-12-17
---

You have two possible jobs with Brave. You want Brave web results inside your own app, or you want to know what Brave's AI answers say about your site. The Brave Search API covers the first job. It does not report on the second.

This post goes through what Brave's official documentation lists for its API, how authentication works, and what it says about limits. Then it covers the second job with AEO API: reading Brave AI answers for your brand, and asking Brave to fetch a page you changed.

## What the Brave Search API offers

The Brave API documentation lists these products: LLM Context, Answers, Web Search, News search, Video search, Image search, Place search, Autosuggest and Spellcheck. There is also an Admin API for exporting usage and listing keys.

Web Search is `GET https://api.search.brave.com/res/v1/web/search`. The docs say a `POST` to the same path takes the same parameters as a JSON body. You pass the query in `q`. Other documented parameters include `count` (up to 20 results), `offset`, `country`, `search_lang`, `freshness` and `safesearch`. Results come back in `web.results`, each with `title`, `url` and `description`. The docs add that if your plan lacks a feature, the parameter is ignored.

## Brave AI answers in the API

Two documented products are aimed at AI use. LLM Context is described as web search for AI agents that returns pre-extracted page content. Answers returns AI-generated answers through an OpenAI-compatible endpoint.

The Answers endpoint is `POST https://api.search.brave.com/res/v1/chat/completions`. The request rules from the docs:

- `messages` must contain exactly one message, with the role `user`. System prompts, assistant turns and history return HTTP 422.
- `stream` defaults to `true`. The docs advise passing it explicitly.
- `enable_citations` defaults to `false`. It requires `stream: true`.
- `model` accepts `brave` or `brave-pro`. The docs say both currently return the same answer.
- `enable_research` runs multiple sequential searches. It needs a plan that includes it.

With `enable_citations` on, each citation arrives as a `<citation>` tag inside `delta.content`. The tag holds JSON with `start_index`, `end_index`, `number`, `url`, `favicon` and `snippet`. Citations are not available in research mode.

```bash
curl https://api.search.brave.com/res/v1/chat/completions \
  -H "X-Subscription-Token: $BRAVE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "brave",
    "stream": true,
    "enable_citations": true,
    "messages": [{"role": "user", "content": "What is a good CRM for a small agency?"}]
  }'
```

### How Brave says it picks and cites pages

The Answers page says answers are grounded in real-time Brave Search results, with verifiable citations. Single search is the default, and research mode refines its strategy with sequential searches. The page does not explain how sources are chosen or ranked, so this post does not either. The same page says the service also powers Brave's Ask Brave feature.

### Brave Leo

Brave Leo is the assistant in the Brave browser. The Answers page does not mention it, and AEO API does not collect from Brave Leo. What AEO API reads from Brave is covered below.

## Authentication, limits and plans

The Brave docs say to send your key in the `X-Subscription-Token` header on every request. Answers also accepts `Authorization: Bearer YOUR_API_KEY`. To get a key, activate a plan on the Plans page, then create a key on the API keys page.

On limits, the rate limit page says each subscription has a per-second limit enforced with a sliding window, and some plans also have a monthly quota. Limits are shared by every key on the plan. Going over returns HTTP 429. The `X-RateLimit-Limit`, `X-RateLimit-Policy`, `X-RateLimit-Remaining` and `X-RateLimit-Reset` headers carry per-second and monthly values. The Answers page lists a default of 2 requests per second.

The documentation overview says every plan includes $5 in free credits each month. For current prices, read the official [Brave pricing page](https://api-dashboard.search.brave.com/documentation/pricing).

## Submitting pages to Brave is a different job

None of the endpoints above tell you whether Brave's AI answers cite your site. You can send Answers a question and read the citations in that one response. That is one sample, from your own request, with your own settings.

AEO API handles the measuring side. It does not return Brave web results for your app. It saves answers to your questions and reports on your brand. The [Brave page](https://aeoapi.dev/ai-visibility/brave) lists two collection options. AI summaries on Brave Search results use `platform=brave` with `mode=ai_overview`. Brave Ask answers use `platform=brave` with `mode=ai_mode`. Track them as separate series.

Brave is available on the Optimizer plan only, and it is enabled per account. Check what your account can collect first. This read uses zero credits and needs a key with `account:read`.

```bash
export AEO_API_BASE_URL="https://api.aeoapi.dev"

curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "view=sources"
```

In `data.capabilities`, use a platform and mode pair only when `available` is `true`. If it is `false`, `reason` gives the current restriction. The [source coverage page](https://aeoapi.dev/docs/source-coverage) explains the rest of the fields. Brave Ask answers cost 8 credits each. For the AI summaries price, [contact AEO API](https://aeoapi.dev/contact) before you schedule them.

## Read Brave citations for your brand

Once answers are saved, read the visibility dataset with a key that has `analytics:read`. Read requests use no credits. Set `START_AT` and `END_AT` to RFC 3339 timestamps that cover your collections.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=brave" \
  --data-urlencode "mode=ai_overview"
```

The response includes `mention_rate`, the share of valid answers that mention your brand, and `owned_citation_rate`, the share of answers that cite a page on one of your verified domains. To see which pages are cited, read the `citations` dataset. It lists cited URLs, most-cited first, and takes `brand_id`, `month`, `limit` and `offset`.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/citations" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "month=2026-12" \
  --data-urlencode "limit=50"
```

The [citation analysis guide](https://aeoapi.dev/docs/guides/citation-analysis) lists the filters, including `engine` and `ai_search`.

## Submit a changed page to Brave

Brave Search runs on its own web index, separate from Google and Bing. A page Google has indexed may not be in Brave yet. On the Optimizer plan, you can ask Brave Search to fetch a page again after you edit it. That is all a submission does.

Use the `brave_submit` workflow on `POST /v2/runs`. The page must be a public HTTP or HTTPS URL on a registered brand domain or one of its subdomains. The key needs `brands:write` and must be an editor, owner or service key. Submissions use zero credits. Generate `SUBMIT_KEY` once with `uuidgen` and keep it if you retry the same submission.

```bash
curl --fail-with-body 'https://api.aeoapi.dev/v2/runs' \
  -H "Authorization: Bearer $AEO_API_KEY" \
  -H "Idempotency-Key: $SUBMIT_KEY" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<JSON
{
  "workflow": "brave_submit",
  "brand_id": "$BRAND_ID",
  "url": "https://example.com/pricing"
}
JSON
```

HTTP 202 returns the submitted page in `data.url`. Save `data.poll_url` as `POLL_PATH`, then read it with a key that has `brands:read`.

```bash
POLL_PATH="<data.poll_url from the 202 response>"

curl --fail-with-body "https://api.aeoapi.dev$POLL_PATH" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

While `data.status` is `in_progress`, wait and check again. `submitted` means Brave Search accepted the URL. A `failed` submission can be tried again later. The [Brave submission guide](https://aeoapi.dev/docs/guides/submit-to-brave) has the full steps.

## Limits to plan for

- Brave is Optimizer only and enabled per account. Read `GET /v2/account?view=sources` before you build on it.
- The account limit is 10 new URLs per rolling 24 hours. If you submit the same URL for the same brand within 24 hours, you get the earlier run. HTTP 429 means wait for the period in `Retry-After`.
- `submitted` means Brave accepted the URL. Brave decides whether and when the page appears in results.
- Brave Leo is not a collection source.
- AEO API is not the Brave Search API. For Brave web results in your own app, use Brave's API and its [documentation](https://api-dashboard.search.brave.com/documentation).

After your next page edit, submit the URL, then read the `citations` dataset a few collections later to see whether Brave's answers cite it.
