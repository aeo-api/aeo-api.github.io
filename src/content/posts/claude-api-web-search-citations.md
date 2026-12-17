---
title: "Claude API web search and citations: read the sources Claude cites"
seoTitle: "Claude API web search and citations explained"
description: "How the Claude API web search tool works, where citations appear in the response, and how to read cited URLs for your own prompts. Includes cURL and Python."
pubDate: 2026-12-17
---

You want Claude to search the web from your own code and to read the pages it cites. This post answers both from Anthropic's documentation, with a request you can run and a script that pulls the cited URLs out of the response.

AEO API does not collect Claude answers today. The [Claude page](https://aeoapi.dev/ai-visibility/claude) says "Claude collection is not available today". Claude is accepted as a `platform` value in reports and filters, but no Claude answers are collected. Everything in the Claude sections below uses Anthropic's own API, not AEO API.

## What the Claude API is

Anthropic's [API overview](https://platform.claude.com/docs/en/api/overview) describes the Claude API as a RESTful API at `https://api.anthropic.com`. Its main endpoint is the Messages API, `POST /v1/messages`. For a direct HTTP request you send an API key, an `anthropic-version` header and `content-type: application/json`. The overview shows `2026-10-21` as an example version. If you use one of Anthropic's client SDKs, it sends those headers for you.

You need a Claude Console account to get a key. The API is separate from the Claude app. The rest of this post is about the API.

## How the Claude web search tool works

Web search is a tool you add to a Messages request. Anthropic's [web search tool page](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) describes three steps:

1. Claude decides when to search based on the prompt.
2. The API runs the searches and gives Claude the results. This can repeat several times in one request.
3. At the end of its turn, Claude writes a final response with cited sources.

The docs say Claude searches when a request depends on information that is current, changing or outside its training data, such as recent news, current prices, or organizations and products that might have changed. It answers directly, without searching, for stable knowledge such as math or coding concepts. You can steer this in your system prompt, and `max_uses` caps the number of searches in a turn.

The tool definition takes a `type`, a `name` and these optional settings:

| Field | What the docs say |
| --- | --- |
| `max_uses` | Limits the number of searches in a single turn. |
| `allowed_domains` | Only include results from these domains. |
| `blocked_domains` | Never include results from these domains. |
| `user_location` | Localizes results. `type` must be `approximate`, and you give at least one of `city`, `region`, `country` or `timezone`. |

Use `allowed_domains` or `blocked_domains`, not both. A request with both returns a 400 error. The page lists three tool versions: `web_search_20250305`, `web_search_20260209` and `web_search_20260318`. This request uses the basic one:

```bash
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2026-10-21" \
  -H "content-type: application/json" \
  -d '{
    "model": "claude-opus-5-5",
    "max_tokens": 4096,
    "messages": [
      {
        "role": "user",
        "content": "What should homeowners compare when choosing a plumber in Chicago?"
      }
    ],
    "tools": [{
      "type": "web_search_20250305",
      "name": "web_search",
      "max_uses": 5
    }]
  }'
```

Two costs and one switch to know about. Web search costs $10 per 1,000 searches on the Claude API, plus the normal token costs, and search results count as input tokens. A failed search is not billed. An organization administrator can disable web search in the Claude Console. If it is disabled, a request that includes the tool fails with a 400 `invalid_request_error`.

## How citations come back in a response

The response `content` array holds several block types in order. Anthropic's example shows this sequence:

- A `text` block where Claude says it will search.
- A `server_tool_use` block with `name` set to `web_search` and the query in `input.query`.
- A `web_search_tool_result` block whose `content` is a list of `web_search_result` objects.
- Final `text` blocks, some of which carry a `citations` array.

Each `web_search_result` has `url`, `title`, `page_age` and `encrypted_content`. Each entry in a text block's `citations` array has `type` set to `web_search_result_location`, plus `url`, `title`, `encrypted_index` and `cited_text`, which holds up to 150 characters of the cited content. The docs state that citations are always enabled for web search.

Two details matter for your code. A search that runs but matches nothing returns an empty `content` list, not an error. And when the tool does hit an error, such as `max_uses_exceeded` or `too_many_requests`, the API still returns HTTP 200 and puts a `web_search_tool_result_error` object in the body. Check the body, not only the status code.

If you continue the conversation, send the assistant's content blocks back unchanged. The docs say a missing or modified `encrypted_content` fails with a 400 validation error.

## What the docs say about which sources Claude cites

The documentation says citations point to "sources drawn from search results" and says Claude decides when to search. It does not describe how results are ranked, which sites are preferred, or how a search result becomes a citation. The only source controls it documents are the ones you set on the tool: `allowed_domains`, `blocked_domains`, `user_location`, and an organization-level domain restriction in the Console.

So the reliable way to learn which sources Claude cites for your category is to ask the API your own prompts and read the cited URLs. Citations vary between runs, so one answer is a sample. Repeat each prompt before you draw a conclusion.

## Read the cited sources for your own prompts

This script sends one prompt with the web search tool and prints each search query and every cited URL. It uses only fields from the documented response above. It reads `ANTHROPIC_API_KEY` from your environment.

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=4096,
    messages=[
        {
            "role": "user",
            "content": "What should homeowners compare when choosing a plumber in Chicago?",
        }
    ],
    tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}],
)

cited = {}
for block in response.content:
    if block.type == "server_tool_use":
        print("query:", block.input.get("query"))
    if block.type == "text" and getattr(block, "citations", None):
        for c in block.citations:
            cited[c.url] = c.title

for url, title in cited.items():
    print(url, "|", title)

print("searches:", response.usage.server_tool_use.web_search_requests)
```

Loop this over your prompt list and count how often each domain appears. The `usage.server_tool_use.web_search_requests` value tells you how many searches each answer used, which is also how the search charge is counted. Keep answers without `citations` in a separate group when you report.

## Measure the engines AEO API collects

Claude SEO work, meaning checking whether Claude mentions your brand and which pages it cites, needs repeated answers to the same prompts. The Claude API gives you that for Claude.

AEO API does not read these Claude citations for you, but it does the same job for the engines it collects. The [AI search engines page](https://aeoapi.dev/ai-visibility) lists each engine and what AEO API collects for it. For example, ChatGPT API answers with and without web search are base sources, and Gemini has an API mode. Several other engines, such as Perplexity and Copilot Search, are enabled per account.

Check which `platform` and `mode` pairs your account can collect before you start a run. The [source coverage guide](https://aeoapi.dev/docs/source-coverage) describes this read. It needs a key with `account:read` and uses zero credits.

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  --data-urlencode "view=sources" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

Use a pair only when its `available` value is `true`. Then follow the [three-call quickstart](https://aeoapi.dev/docs/three-call-quickstart): create a brand with your prompts using `POST /v2/brands`, start a collection run with `POST /v2/runs` and a `max_units` credit cap, and read the run with `GET /v2/runs/{run_id}`.

When the run is `completed`, read brand visibility for the collection window:

```bash
curl --fail-with-body --get "$AEO_API_BASE_URL/v2/analytics/visibility" \
  -H "Authorization: Bearer $AEO_API_KEY" \
  --data-urlencode "brand_id=$BRAND_ID" \
  --data-urlencode "start_at=$START_AT" \
  --data-urlencode "end_at=$END_AT"
```

Read `mention_rate` together with `coverage.valid_answers` in each item of `data`, and keep each value with its collection mode and market. The [first visibility result guide](https://aeoapi.dev/docs/first-visibility-result) walks through it.

## Limits and caveats

- AEO API does not collect Claude answers today. Filters accept `claude` as a platform value, but your account cannot collect Claude until a source row with `platform` set to `claude` and `available` set to `true` appears in the source view. If you want Claude coverage, [contact us](https://aeoapi.dev/contact).
- AEO API does not resell Claude model access. The Claude calls in this post go to Anthropic and are billed by Anthropic.
- Anthropic documents no ranking or selection rules for cited sources. Treat counts from your own runs as samples.
- Web search must be enabled for your Anthropic organization, and each search is billed at the documented rate.

Next call: run the Python script on ten of your real prompts, and run the `view=sources` request to see which engines your AEO API account can collect.
