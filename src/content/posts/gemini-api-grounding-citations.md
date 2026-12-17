---
title: "Gemini API grounding and citations: what the response contains and how to track it for a brand"
seoTitle: "Gemini API grounding and citations: read and track them"
description: "Gemini API guide: how grounding with Google Search works, what groundingMetadata and citations hold, and how to read Gemini answers for a brand with AEO API."
pubDate: 2026-12-17
---

A Gemini API call returns an answer with no sources unless you ask for them, and the page in Google's developer docs that covers this is the one on grounding with Google Search. Grounding is the switch that lets a Gemini model search the web before it answers and return the pages it relied on. Without it, the API returns text from the model alone, and there is nothing to cite.

This post covers what Google documents about the Gemini grounding API and its citations, what you read out of a response, and what a developer can and cannot say about the answer a person sees in Gemini. Then it shows the same question tracked for a brand with AEO API, with a cURL call to read the result.

## What grounding with Google Search does

Google's [grounding documentation](https://aistudio.google.com/docs/google-search?generate-content=true) says grounding connects the Gemini model to real-time web content and works with all available languages. You turn it on by adding the `google_search` tool to the request. The docs describe five steps:

1. Your application sends a prompt with the `google_search` tool enabled.
2. The model analyzes the prompt and decides whether a Google Search can improve the answer.
3. If it decides yes, it generates one or more search queries and runs them.
4. It processes the results and writes the answer.
5. The API returns the answer together with the citation data.

Step 2 matters. Enabling the tool lets the model search. It does not force a search on every prompt, so some grounded requests can come back with no search queries.

A `generateContent` request with the tool enabled looks like this in Google's REST example:

```bash
curl "https://generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -X POST \
  -d '{
    "contents": [{"parts": [{"text": "Who won the euro 2024?"}]}],
    "tools": [{"google_search": {}}]
  }'
```

The page also documents a newer Interactions API. There the request goes to `POST https://generativelanguage.googleapis.com/v1beta/interactions` with `"tools": [{"type": "google_search"}]`, and the citations arrive as `url_citation` annotations on the text. The rest of this post uses the `generateContent` shape, because that is where Google documents `groundingMetadata`. The docs state that older models use a tool named `google_search_retrieval`, and that for all current models you use `google_search`.

## What groundingMetadata holds

When a response is grounded, the candidate includes a `groundingMetadata` field. Google lists these members:

| Field | What the docs say it holds |
| --- | --- |
| `webSearchQueries` | The search queries linked to cited sources in the final response. |
| `searchEntryPoint` | The HTML and CSS to render the required Search Suggestions. |
| `groundingChunks` | The web sources, each with a `uri` and a `title`. |
| `groundingSupports` | Links between a text `segment` and one or more `groundingChunkIndices`. |

Each entry in `groundingSupports` has a `segment` with `startIndex` and `endIndex`, and a list of indices into `groundingChunks`. In Google's sample, the first support covers characters 0 to 85 of the answer and points at chunk 0, and the second covers 86 to 210 and points at chunks 0 and 1. Chunk 0 and chunk 1 are the two cited sources, so a sentence can rest on more than one page.

Google's docs call `groundingSupports` the key to building inline citations. To add them, read each support, take its `endIndex`, and insert a link for every chunk index it lists. Google's Python sample sorts the supports by `endIndex` in descending order first, so that inserting a link does not shift the positions of the ones still to come.

Note two details:

- In the docs' sample, the `uri` in a chunk is a `vertexaisearch.cloud.google.com` address and the `title` is a domain such as `aljazeera.com`. The docs do not show the publisher's own URL in `uri`.
- `webSearchQueries` is for attribution and debugging. Google says not to use it to count billed queries, because the model can run extra queries during reasoning that do not appear there but still count toward billing.

## Billing and limits for grounding

The same page documents the cost model:

- For Gemini 3 and newer models, the project is billed for each search query the model decides to run. The docs list 5,000 free search requests per month, shared across Gemini 3 and newer models, then $14 per 1,000 search requests.
- For Gemini 2.5 and older models, billing is per prompt.
- On Gemini 3 and newer models in the Paid Tier of the Gemini Developer API, the default limit is 1,500 requests per day per project. You can ask for more in Google AI Studio.

The supported-models table on that page lists the models that support grounding, so check it before you pick a model for a tracking job.

## What the API returns and what people see in Gemini

A developer running a grounded prompt sees the `groundingMetadata` above. Someone using the Gemini apps sees an answer in a chat window. Google's [Gemini Apps Help](https://support.google.com/gemini/answer/13594961) calls the consumer product Gemini Apps, also referred to as the Gemini app, and describes the Gemini web app at gemini.google.com.

The grounding documentation describes the API response only. It does not describe how the Gemini app decides when to search or how it presents sources, so this post does not claim either. What follows from the API docs alone is that an API answer depends on your choices: which model, whether `google_search` is enabled, and whether the model decides to search for that prompt. Two requests that differ in those choices are different measurements of Gemini.

That is why AEO API keeps them apart. The [Gemini page](https://aeoapi.dev/ai-visibility/gemini) describes three collection modes under `platform=gemini`:

- `api_normal` asks the Gemini API without web search.
- `api_web` asks the Gemini API to search the web before it answers.
- `ui_normal` collects the answer from the Gemini website, which is what a person using Gemini reads.

The page says the modes can give different answers to the same question, so report each mode as its own series. It also says Gemini is a separate engine from Google AI Overviews and Google AI Mode, which are reported under `platform=google`.

## Track Gemini answers for a brand with AEO API

Calling the Gemini API yourself tells you what one prompt returns once. To know how often Gemini mentions a brand across repeated answers, and which pages it cites, you need saved questions, repeated collection and a place to read the aggregate. AEO API covers those three parts. Setup follows [Getting started](https://aeoapi.dev/docs/getting-started): set the API origin and a server-side key.

```bash
export AEO_API_BASE_URL="https://api.aeoapi.dev"
export AEO_API_KEY
```

First check which sources your account can use. This read uses zero credits and needs a key with `account:read`.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  --data-urlencode "view=sources" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

Read `data.capabilities`. Each row is a platform and mode pair, and you should use a pair only when `available` is `true`. If it is `false`, `reason` says why. This check matters for Gemini because availability differs by mode. Per the engine data, Gemini API answers without web search are a base collection source. Gemini API answers with web search and Gemini website answers are enabled per account.

Once you have a brand and saved prompt IDs, start a collection run for the pair you want. `max_units` is the most credits you authorize for the run. Gemini API answers cost 15 credits each and Gemini website answers cost 10, so a run of 20 prompts on `api_normal` can use up to 300 credits.

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/runs" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $COLLECTION_REQUEST_KEY" \
  --output run-response.json \
  --data-binary @- <<'JSON'
{
  "workflow": "collect",
  "brand_id": "BRAND_ID",
  "prompt_ids": ["PROMPT_ID"],
  "market": {"country": "US", "city": "Chicago", "language": "en"},
  "sources": [{"platform": "gemini", "mode": "api_normal"}],
  "max_units": 15
}
JSON
```

Replace the placeholders with the IDs your brand and prompts returned. Follow `data.poll_url` in the response, or send `GET /v2/runs/{run_id}` with the returned `data.id`, and wait until `data.state` is `completed`.

## Read mentions and citations

Reading results uses no credits and needs a key with `analytics:read`. Ask for the visibility dataset for Gemini, with one row for each collection source. `START_AT` and `END_AT` are RFC 3339 timestamps with offsets. The start is included and the end is excluded.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=gemini" \
  --data-urlencode "group_by=source"
```

Each item in `data` carries `platform`, `mode`, `mention_rate` and `coverage`. Read `mention_rate` next to `coverage.valid_answers`, the number of answers behind the rate. If `data` is empty or the rate is `null`, there is no rate for that selection, so check the brand and the time window.

To see the answers behind the number, read the `prompts` dataset with evidence:

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/prompts" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=gemini" \
  --data-urlencode "include_evidence=true"
```

Evidence can include the question ID and version, the collection time, the answer text, mentions and cited URLs. Check `text_truncated` before you present an excerpt as the full answer. For counts across answers, read `GET /v2/analytics/citations` with `section=urls` or `section=domains`. The citations dataset returns counts of valid answers, answers with displayable citations, distinct domains and distinct URLs.

The Gemini page says answers that used web search can include cited pages, and that AEO API stores the cited URLs with the answer. Collect under `api_web` if you want citations from the Gemini API.

## Limits to plan around

- Grounding only happens when the Gemini model decides to search. A grounded request can come back without queries or citations.
- Google's `webSearchQueries` is not a billing count. Billing on Gemini 3 and newer models counts every unique non-empty query the model runs, including uncited ones.
- Per the engine data, Gemini API answers with web search and Gemini website answers are enabled per account. Check `GET /v2/account` with `view=sources` before you schedule them.
- Credits differ by mode: 15 for a Gemini API answer, 10 for a Gemini website answer. Set `max_units` on every run.
- Keep modes and markets in separate series. A mention rate from `api_normal` does not describe what the Gemini website shows.
- Reports describe the answers collected. They do not describe every answer a person might receive.

Next, call `GET /v2/account` with `view=sources`, find the Gemini pairs your account can use, and run one saved question on each before you compare them. The [source coverage guide](https://aeoapi.dev/docs/source-coverage) lists collection prices, and the [API reference](https://aeoapi.dev/docs/api-reference) has every request field.
