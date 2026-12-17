---
title: "AI search engines: a list of eight, which cite sources, and which have an AI search API"
seoTitle: "AI search engines list and which have an AI search API"
description: "An AI search engine list covering ChatGPT, Perplexity, Gemini, Claude, Copilot, Google AI Overviews, Grok and Brave, with source citations and API access."
pubDate: 2026-12-17
---

Lists of AI search engines mix chat assistants, search engines with an AI box on top, and developer APIs. They are different things. A person types a question into one, a program calls another, and some engines are only the first kind.

This post is an AI search engine list of eight: ChatGPT, Perplexity, Gemini, Claude, Copilot, Google AI Overviews, Grok and Brave. For each one it states what the vendor's own pages say it is and whether the vendor says it cites sources. Then it answers the question behind "ai search api": which of the eight have an official developer API, and what that API returns. The last part shows which of these engines AEO API collects answers from, and under what condition.

The list is in no order.

## The eight AI search engines

### ChatGPT

OpenAI introduced [ChatGPT search](https://openai.com/index/introducing-chatgpt-search/) as a way for ChatGPT to search the web. The page says that chats now include links to sources, such as news articles and blog posts, and that you can open them from the Sources button under a response.

### Perplexity

Perplexity documents its developer platform at [docs.perplexity.ai](https://docs.perplexity.ai/getting-started/overview). The Search API returns ranked web results with a title, URL and snippet for each one. The [Agent API quickstart](https://docs.perplexity.ai/docs/agent-api/quickstart) says a request that enables the `web_search` tool returns a `search_results` item with each result's title, URL and snippet. A request without that tool returns no citations. Perplexity's developer docs do not describe the consumer product.

### Gemini

Google's [Gemini Apps help page](https://support.google.com/gemini/answer/13278668) says Gemini Apps give you direct access to Google AI, for help with writing, planning and learning. That page does not say whether responses show sources. Google's developer docs for grounding do: when a Gemini API request uses Grounding with Google Search, the response includes citations that link a span of the answer to a source URL.

### Claude

Anthropic's [product page](https://claude.com/product/overview) lists web search as a capability: search the web for current information. The [help article on web search](https://support.claude.com/en/articles/10684626-enabling-and-using-web-search) says every response includes citations, with source links for further reading.

### Copilot

Microsoft's [Copilot Search page](https://explore.microsoft.com/en-us/bing/copilot-search/) says Copilot Search has evolved into two experiences on Bing, AI Mode and AI Overview, both powered by Copilot technology. It says AI Mode answers are grounded in web information, link to sources, and display the references used to generate the answer.

### Google AI Overviews

Google's [Search Help](https://support.google.com/websearch/answer/14901683) calls AI Overviews a core Google Search feature. It describes them as an AI-generated snapshot with key information and links to dig deeper, and it tells readers to click the links to supporting information when they double-check a response.

### Grok

xAI's [developer docs](https://docs.grok.com/docs/overview) describe the Grok API as the way to build with Grok models. They list web search among the tools, and the [Web Search tool page](https://docs.grok.com/docs/guides/tools/search-tools) says it lets Grok search the web in real time and browse pages. It points to a separate Citations page for retrieving citations from search results. xAI's developer docs do not describe the Grok assistant itself or say whether it shows sources.

### Brave

Brave's [AI page](https://brave.com/ai/) says Ask Brave synthesizes content from webpages into AI-powered answers on the search results page and that it always cites its sources. The same page calls Leo the AI assistant built into the Brave browser. It does not say whether Leo cites sources.

## Which of these have an AI search API

"AI search API" means two different things, and the vendors' docs separate them.

The first meaning is an API that returns search results for your own model to read. The second is an API that returns a generated answer with citations. Some vendors offer one, some offer both, and for some of these engines the docs describe no API at all.

| Engine | Official developer API that returns cited answers | Where it is documented |
| --- | --- | --- |
| ChatGPT | Yes. The web search tool in the Responses API returns inline `url_citation` annotations and a `sources` list. | [OpenAI web search guide](https://developers.openai.com/api/docs/guides/tools-web-search) |
| Perplexity | Yes. `POST https://api.perplexity.ai/search` returns ranked results with no generated answer. For an answer with citations, the docs point to the Agent API and its `web_search` tool. | [Perplexity API overview](https://docs.perplexity.ai/getting-started/overview) |
| Gemini | Yes. Grounding with Google Search in the Gemini API returns `url_citation` annotations. | [Grounding with Google Search](https://aistudio.google.com/docs/google-search) |
| Claude | Yes. The `web_search` tool in the Messages API returns citations with `url`, `title` and `cited_text`. | [Claude web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) |
| Copilot | Microsoft documents no Copilot Search API. It documents Grounding with Bing Search in Foundry Agent Service, which is a different product. | [Grounding with Bing Search](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/bing-grounding) |
| Google AI Overviews | Google describes a Search feature and documents no API for it. | [Search Help](https://support.google.com/websearch/answer/14901683) |
| Grok | Yes. The Web Search tool is part of the xAI API, with citations retrievable from search results. | [Web Search tool](https://docs.grok.com/docs/guides/tools/search-tools) |
| Brave | Yes. The Answers API is a single OpenAI-compatible endpoint, `POST https://api.search.brave.com/res/v1/chat/completions`. Set `enable_citations` to `true` for inline citations. Citations require `stream` set to `true`. | [Brave Search API docs](https://api-dashboard.search.brave.com/documentation/services/answers) |

One detail matters before you build on any of these.

An API answer is not the same as what a person sees in the product. Brave's docs say the Answers API is the same service that powers Ask Brave, which is the closest match in this list. For the others, the docs describe a model with a search tool. They do not say the output matches the consumer app, so do not assume it does.

## What an AI search API does not tell you

A search API answers a question you ask. It does not tell you what an engine says about your brand when other people ask. If you run a bakery software company, a call to any API above returns one answer to one question at one moment. It does not show how often the engine names you, which competitors it names, or which pages it cites across many repeated answers.

AEO API sends your saved questions to each engine, stores every answer with the market and the time, and reports mention rate, share of voice and cited pages. It is not an API for building an assistant on top of ChatGPT, Gemini or any engine on this list.

## Which engines AEO API collects from

The table copies the availability wording from the AEO API engine pages. Each engine name links to its page.

| Engine | Does AEO API collect answers | Condition |
| --- | --- | --- |
| [ChatGPT](https://aeoapi.dev/ai-visibility/chatgpt) | Yes | API answers, with and without web search, are base sources. Website answers are enabled per account. |
| [Perplexity](https://aeoapi.dev/ai-visibility/perplexity) | Yes | Website answers with their cited sources, enabled per account. |
| [Gemini](https://aeoapi.dev/ai-visibility/gemini) | Yes | The API mode is a base source. Web search and website modes are enabled per account. |
| [Claude](https://aeoapi.dev/ai-visibility/claude) | No | Claude collection is not available today. `claude` is accepted as a platform value in reports and filters. |
| [Copilot](https://aeoapi.dev/ai-visibility/copilot) | Yes, for Copilot Search in Bing | Enabled per account. The Copilot chat app is not a source today. |
| [Google AI Overviews](https://aeoapi.dev/ai-visibility/google-ai-overviews) | Yes | Enabled per account. Google AI Mode is a separate source. |
| [Grok](https://aeoapi.dev/ai-visibility/grok) | Yes | Optimizer plan, enabled per account. |
| [Brave](https://aeoapi.dev/ai-visibility/brave) | Yes, for Brave Search AI summaries and Brave Ask | Optimizer plan, enabled per account. Brave Leo is not a collection source. |

Do not infer coverage from the table beyond what it states. A row that says enabled per account means your account may not have it yet.

## Check what your account can collect

Before you schedule anything, ask the API which platform and mode pairs your account can use. The request reads `GET /v2/account` with `view=sources`. It needs a key with the `account:read` scope and uses zero credits. The base URL is `https://api.aeoapi.dev`.

```bash
export AEO_API_BASE_URL="https://api.aeoapi.dev"

curl --fail-with-body --get "$AEO_API_BASE_URL/v2/account" \
  --data-urlencode "view=sources" \
  -H "Authorization: Bearer $AEO_API_KEY"
```

Each row in `data.capabilities` describes one platform and mode pair. Use a pair only when `available` is `true`. When it is `false`, read `reason` for the current restriction.

```python
import os
import requests

response = requests.get(
    f"{os.environ['AEO_API_BASE_URL']}/v2/account",
    params={"view": "sources"},
    headers={"Authorization": f"Bearer {os.environ['AEO_API_KEY']}"},
    timeout=30,
)
response.raise_for_status()

for row in response.json()["data"]["capabilities"]:
    print(row["platform"], row["mode"], row["available"])
```

The [source coverage guide](https://aeoapi.dev/docs/source-coverage) lists the other fields on each row, including `countries` and `rights_status`, and the credits each collection option costs. The full request and response shapes are in the [API reference](https://aeoapi.dev/docs/api-reference).

## Limits and caveats

- Vendor products and docs change. Microsoft's page now describes Copilot Search as two experiences on Bing, so check the current wording before you quote it.
- A search API returns one answer. Mention rate needs many repeated answers to the same questions.
- AEO API does not collect Claude answers today, and Grok and Brave require the Optimizer plan.
- An empty or `false` row in `data.capabilities` means the pair is not ready for your account. Use the [contact page](https://aeoapi.dev/contact) to ask about a source you need.

Run the sources call first. Its output decides which of these engines you can track today.
