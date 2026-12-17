import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

// llms.txt: a plain-text map of the blog for AI agents (llmstxt.org format).
export const GET: APIRoute = async ({ site }) => {
  const posts = (await getCollection('posts', ({ data }) => !data.draft)).sort(
    (a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf()
  );
  const lines = [
    '# AEO API blog',
    '',
    '> Developer guides to AI search APIs and AI answer tracking, with AEO API examples.',
    '',
    '## Posts',
    '',
    ...posts.map((p) => `- [${p.data.title}](${new URL(`/posts/${p.id}/`, site).href}): ${p.data.description}`),
    '',
    '## AEO API',
    '',
    '- [Website](https://aeoapi.dev): product overview and pricing',
    '- [Documentation](https://aeoapi.dev/docs): guides and endpoint reference',
    '- [Docs for AI agents](https://aeoapi.dev/llms.txt): the full docs index in llms.txt format',
    '- [MCP server](https://aeoapi.dev/docs/mcp): connect an AI assistant to AEO API',
    '',
  ];
  return new Response(lines.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
