---
title: "Grok API: how to call it, what its citations return, and how to measure what Grok says about your brand"
seoTitle: "Grok API: call it, read citations, measure Grok answers"
description: "Grok API guide: call xAI's Responses endpoint, turn on web search, read citations, then collect Grok answers about your brand with AEO API on Optimizer."
pubDate: 2026-12-17
---

xAI's developer docs for the Grok API explain how to send a prompt to a Grok model and read the reply. That is a different job from the one many marketing and product teams have, which is finding out what Grok tells people about their company.

This post covers both. First, what the Grok API is, how to call it, and which web search and citation fields xAI documents. Then how AEO API measures Grok answers about a brand. Grok collection in AEO API is available on the Optimizer plan only, and it is enabled per account. Check your account before you plan around it. The check is shown below.

## What the Grok API is

The Grok API is xAI's API for building with Grok models. The [overview page](https://docs.grok.com/docs/overview) gives the base URL as `https://api.x.ai/v1` and describes `POST https://api.x.ai/v1/responses` as the text generation endpoint. You create an API key in the xAI console and send it as a bearer token in the `Authorization` header. The overview's example model is `grok-4.7`.

```bash
curl https://api.x.ai/v1/responses \
  -H "Authorization: Bearer $XAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "grok-4.7",
    "input": "What should homeowners compare when choosing a plumber in Chicago?"
  }'
```

The overview also shows the OpenAI Python SDK pointed at the xAI base URL, the Vercel AI SDK through `@ai-sdk/xai`, and xAI's own Python SDK, `xai_sdk`.

```python
from openai import OpenAI

client = OpenAI(
    api_key="<YOUR_XAI_API_KEY_HERE>",
    base_url="https://api.x.ai/v1",
)

response = client.responses.create(
    model="grok-4.7",
    input="What should homeowners compare when choosing a plumber in Chicago?",
)

print(response.output_text)
```

This call returns what the model generates for the input you send. It is useful for building features on top of Grok. On its own it does not tell you what Grok says to a person who asks the same question.

## Turn on web search

The [web search guide](https://docs.grok.com/docs/guides/live-search) describes one mechanism. You add a web search tool to the `tools` array of a Responses API request. In the OpenAI-compatible form the entry is `{"type": "web_search"}`. The tool lets Grok search the web in real time and browse pages. The guide's examples all add the tool explicitly, and the page does not say what happens when you leave it out.

```bash
curl https://api.x.ai/v1/responses \
  -H "Authorization: Bearer $XAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "grok-4.7",
    "input": "What should homeowners compare when choosing a plumber in Chicago?",
    "tools": [{"type": "web_search"}]
  }'
```

The guide documents these tool parameters:

| Parameter | What it does |
| --- | --- |
| `allowed_domains` | Restricts search and browsing to the listed domains, up to 5. |
| `excluded_domains` | Excludes the listed domains, up to 5. |
| `enable_image_understanding` | Gives the model a `view_image` tool for images it finds while browsing. |
| `enable_image_search` | Lets Grok embed relevant images in the response. |
| `user_location` | Localizes results with optional `country`, `city`, `region` and `timezone`. The Responses API requires `"type": "approximate"`. |

You cannot send `allowed_domains` and `excluded_domains` in the same request. The page itself places the domain filters under `filters` in one example and at the top level in its parameter table, so test the shape against your client before you depend on it.

## Read citations from the Grok API

The [citations page](https://docs.grok.com/developers/tools/citations) documents three things.

- `response.citations` in the xAI SDK lists every source the agent encountered. It is returned by default. It can include sources that the final answer does not cite.
- Inline citations appear in the text as `[[N]](url)`, with `N` starting at 1. In the Responses API they are on by default, and you turn them off with `include: ["no_inline_citations"]`. In the xAI Python SDK they are off by default, and you turn them on with `include=["inline_citations"]`. xAI notes that enabling them does not guarantee the model cites a source in every answer.
- Each `output_text` block can carry an `annotations` array. Each annotation has `type` (always `url_citation`), `url`, `start_index`, `end_index` and `title`, where `title` is the visible citation number.

Reading annotations with the OpenAI SDK looks like this:

```python
for item in response.output:
    if item.type == "message":
        for content in item.content:
            if content.type == "output_text":
                for annotation in content.annotations:
                    print(annotation.title, annotation.url, annotation.start_index, annotation.end_index)
```

These fields describe the answer your own request produced. Your prompt, your tool settings and your model choice shape that answer. A person typing the same question into Grok does not control any of those settings.

## What the Grok API does not tell you

If the goal is brand measurement, the API leaves several things for you to build. You need a saved list of questions, a market for each one, repeated collection over time, a way to detect your brand and your competitors in each answer, and storage for the history. The Grok API returns text and citations for one request. It does not return a mention rate.

AEO API takes the other side of the problem. It collects the answer Grok gives in its assistant, which AEO API labels `platform=grok` with `mode=ui_normal`. It stores each answer with the question, the market and the collection time, then scores it for brand mentions, competitor mentions and cited pages.

## Check that your account can collect Grok

Grok is available on the Optimizer plan only, and it is enabled per account. Confirm your own account with one read request. It uses zero credits and needs a key with `account:read`.

```bash
export AEO_API_BASE_URL="https://api.aeoapi.dev"

curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "view=sources"
```

Read `data.capabilities`. Use the `grok` and `ui_normal` pair only when its `available` value is `true`. If it is `false`, read `reason`. If no pair for Grok is available, stop here and do not start a run. The [source coverage guide](https://aeoapi.dev/docs/source-coverage) explains each field.

## Collect Grok answers for your brand

Create a brand with the questions you want to track. This request saves one question for a Chicago market. The response returns the brand ID in `data.id` and the saved question IDs in `data.prompt_ids`.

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

Then start a collection run with `POST /v2/runs`. Set `workflow` to `collect`, copy the brand ID and prompt IDs from the brand response, and set `max_units` to the most credits you authorize. Each delivered Grok answer costs 8 credits, so one question in one market with a cap of 8 authorizes one answer.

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
  "sources": [{"platform": "grok", "mode": "ui_normal"}],
  "max_units": 8
}
JSON
```

The key needs `collections:write` and an editor, owner or service role. Use a new `Idempotency-Key` for each new request. If you retry, send the same key and the same body.

Poll the run with the URL returned in `data.poll_url`, or send `GET /v2/runs/{run_id}` with the returned `data.id`, including its `job:` prefix. Keep polling until `data.state` is `completed`, `partial`, `failed` or `cancelled`. When it is `completed`, `data.result` holds the accepted and failed counts and the observation IDs. If the state is `partial`, keep that result apart from completed collections.

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/runs/$RUN_ID" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

If the start request returns HTTP `503` with `source_pending`, wait for the `Retry-After` delay before you retry. If the code is `feature_not_offered`, stop and go back to the account check.

## Read what Grok said

Reading results uses no credits and needs a key with `analytics:read`. This request reads the Grok answers for a brand with the evidence included.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/prompts" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=grok" \
  --data-urlencode "include_evidence=true"
```

Set `START_AT` and `END_AT` to RFC 3339 timestamps with offsets that bracket the collection. Evidence can include the question ID and version, the collection time, the answer text, mentions and cited URLs. Check `text_truncated` before you present an excerpt as the full answer.

For the rate, read the visibility dataset. Read `mention_rate` together with `coverage.valid_answers`, because a rate from a handful of answers says little.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=grok"
```

To put Grok next to your other engines, send the same request with `group_by=source` and no `platform` filter. You get one row per source.

## Limits to plan around

- Grok collection needs the Optimizer plan and is enabled per account. The account source view is the only check that counts.
- Each delivered Grok answer costs 8 credits. Set `max_units` on every run.
- An answer collected through AEO API comes from the Grok assistant, and an answer from the xAI API comes from your own request. The two are different outputs, so do not mix their numbers in one report.
- The xAI citation list can include sources the answer never cites. AEO API evidence lists the cited URLs for each collected answer, so read them there.
- A mention rate with a low `coverage.valid_answers` value is a weak number. Collect more answers before you report it.

Start with the `GET /v2/account?view=sources` call above. If the `grok` and `ui_normal` pair shows `available: true`, run one question and read its evidence. The [API reference](https://aeoapi.dev/docs/api-reference) lists every request field, and the [Grok engine page](https://aeoapi.dev/ai-visibility/grok) describes what is collected.
