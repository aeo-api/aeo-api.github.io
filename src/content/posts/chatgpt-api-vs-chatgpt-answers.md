---
title: "ChatGPT API vs ChatGPT answers: what you can track and how to read it"
seoTitle: "ChatGPT API: what it returns and what to track"
description: "What the ChatGPT API and its web search tool return, why that differs from the ChatGPT app, and how to track brand mentions and citations over time."
pubDate: 2026-12-17
---

If you want a ChatGPT rank tracker, start with what the ChatGPT API gives you. It does not return a position for your brand. It returns an answer, and sometimes the pages that answer cites. This post covers what the OpenAI API returns when you ask it a question, how ChatGPT citations appear in the response, why an API answer is not the same as what a person sees in ChatGPT, and what you can measure instead of a rank.

It then shows how to measure it with AEO API: whether ChatGPT mentions your brand, which URLs it cites, and how both change over time.

## What the ChatGPT API returns

OpenAI's [web search guide](https://developers.openai.com/api/docs/guides/tools-web-search) describes the Responses API. You send a question in `input`. The text answer comes back in `output_text`.

To let the model search the web, add the tool to the `tools` array:

```python
from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="MODEL_NAME",
    tools=[{"type": "web_search"}],
    input="What should homeowners compare when choosing a plumber in Chicago?",
)
print(response.output_text)
```

Replace `MODEL_NAME` with a model that supports the tool. The guide says that, like any other tool, the model can choose to search the web or not based on the content of the input prompt. Adding the tool does not force a search. That matters for tracking, because two answers to the same question can differ in whether a search happened at all.

## How web search and ChatGPT citations appear in a response

When the model searches, the response has two kinds of output item you will read.

A `web_search_call` item holds the ID of the search call. The action taken is in `web_search_call.action`, and the documented action types are `search`, `open_page` and `find_in_page`.

A `message` item holds the answer text in `message.content[0].text`. The cited URLs are in `message.content[0].annotations`. Each `url_citation` annotation has these fields:

```json
{
  "type": "url_citation",
  "start_index": 2606,
  "end_index": 2758,
  "url": "https://...",
  "title": "Title..."
}
```

`start_index` and `end_index` mark where in the text the citation applies. `url` and `title` identify the page.

Citations are not the full list of pages the model read. The guide says inline citations show only the most relevant references, while the `sources` field returns the complete list of URLs the model consulted. To get it, pass `include: ["web_search_call.action.sources"]`.

The guide also lists request options that change what the tool does. `user_location` takes an approximate `country`, `city`, `region` and `timezone`. `filters` takes up to 100 `allowed_domains` or up to 100 `blocked_domains`. Setting `external_web_access` to `false` runs the tool in cache-only mode.

## Why an API answer is not what a person sees in ChatGPT

The web search guide describes the API. OpenAI's help article on [ChatGPT search](https://help.openai.com/en/articles/9237897-chatgpt-search) describes the product people use. Read side by side, they document these differences:

| Topic | API, from the web search guide | ChatGPT, from the help article |
| --- | --- | --- |
| When it searches | The model chooses whether to use the `web_search` tool. | ChatGPT may search automatically when a question would benefit from current information, or the person selects Web search. |
| Location | You can pass `user_location`. | ChatGPT may use an approximate location based on the person's IP address. |
| Memory | Not covered in the guide. | If memory is enabled, ChatGPT may use relevant saved memories when rewriting a search query. |
| Citations | `url_citation` annotations, plus an optional `sources` list. | Responses that use web search may include citations. On the web, the person opens the more options menu and selects View sources. |

The practical result is that your own call to the Responses API is one sample from one product. It is not a record of what your customers were shown.

## There is no rank, so measure these three things

A search engine result page is an ordered list, so a position means something. A ChatGPT answer is generated text. Your brand can be named, left out, or named after a competitor. A page of yours can be cited without the brand appearing in the text. None of these outcomes is a position.

What you can count is this:

- Whether the answer mentions your brand.
- Which URLs the answer cites, and whether any of them are yours.
- How both numbers move when you ask the same questions on a schedule.

One answer tells you little, because the same question can get a different answer a minute later. The useful number is a rate across many answers to a fixed set of questions, reported with how many answers it rests on. What you need is a repeatable measurement.

## Track ChatGPT answers with AEO API

AEO API saves your questions as prompts, sends them to ChatGPT, keeps each answer and reports mention and citation figures. The base URL is `https://api.aeoapi.dev` and requests use a `Bearer` key. Start with a read that confirms your key and lists the sources your account can collect:

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "view=sources"
```

ChatGPT API answers, with and without web search, are among the base collection sources. Answers from the ChatGPT website are enabled per account. Use a pair only when `available` is `true` in `data.capabilities`. The ChatGPT page lists the modes: `api_normal` and `api_web` for API answers, `ui_normal` and `ui_search` for website answers. See the [ChatGPT engine page](https://aeoapi.dev/ai-visibility/chatgpt) and the [source coverage guide](https://aeoapi.dev/docs/source-coverage).

Create a brand with the questions you want to track. The response returns `data.id` and `data.prompt_ids`.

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

Then start a collection run for ChatGPT API answers with web search. Put the brand ID, prompt IDs and market from the brand response into `collection.json`:

```json
{
  "workflow": "collect",
  "brand_id": "<data.id from the brand response>",
  "prompt_ids": <data.prompt_ids from the brand response>,
  "market": {"country": "US", "city": "Chicago", "language": "en"},
  "sources": [{"platform": "chatgpt", "mode": "api_web"}],
  "max_units": 30
}
```

```bash
curl --fail-with-body "$AEO_API_BASE_URL/v2/runs" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $COLLECTION_REQUEST_KEY" \
  --data-binary @collection.json \
  --output accepted.json
```

`max_units` is the most credits you authorize for the run. A ChatGPT API answer costs 20 credits, or 30 with web search, so one prompt with web search needs 30. Follow `data.poll_url` with `GET /v2/runs/{run_id}` until `data.state` is `completed`, `partial`, `failed` or `cancelled`. The [prompt collection guide](https://aeoapi.dev/docs/prompt-collection) has the polling steps. Model API modes run on a daily schedule.

## Read mentions, citations and change over time

Reading results uses no credits and needs a key with `analytics:read`. Set `START_AT` and `END_AT` to RFC 3339 timestamps that cover your collections.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=chatgpt" \
  --data-urlencode "mode=api_web"
```

Each item in `data` includes `mention_rate`, the share of valid answers that mention your brand. It also includes `share_of_voice`, your share of the tracked brand mentions, and `owned_citation_rate`, the share of answers that cite a page on one of your verified domains. Read `coverage.valid_answers` next to each rate. A `null` rate means there is nothing to report for that selection.

To see which URLs ChatGPT cites, call the `citations` dataset for one month:

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/citations" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "month=2026-12" \
  --data-urlencode "engine=chatgpt"
```

The result lists cited pages with the number of answers that cite each one. The [citation analysis guide](https://aeoapi.dev/docs/guides/citation-analysis) covers what to do with the list.

For change over time, use the `prompts` dataset for question-level results. `view=history` returns dated results. `view=compare` takes a `prompt_id` and the previous window in `compare_start_at` and `compare_end_at`. Set `prompt_version` when you need to compare one specific wording. Add `include_evidence=true` to read the answer behind a rate; the evidence can include the answer text, the brands mentioned and the cited URLs.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/prompts" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT" \
  --data-urlencode "platform=chatgpt" \
  --data-urlencode "mode=api_web" \
  --data-urlencode "view=history"
```

## Limits and caveats

- API answers and website answers are separate series. Keep the `mode` with every result and do not merge them.
- The `search_activity` filter separates answers where a web search was observed from answers where it was not. Compare citation figures within one mode.
- Website answers (`ui_normal` and `ui_search`) are enabled per account. Check `GET /v2/account` with `view=sources` before you plan a schedule.
- One answer is one sample. Report `coverage.valid_answers` with every rate.
- AEO API measures what ChatGPT says about your brand. It does not let you build an app on ChatGPT. For that, use OpenAI's API.

Run the `view=sources` call first. If a `chatgpt` pair shows `available: true`, you can start a collection for it.
