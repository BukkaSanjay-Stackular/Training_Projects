import Anthropic from '@anthropic-ai/sdk';

export class ClaudeClient {
  private client: Anthropic;

  constructor() {
    this.client = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY });
  }

  async generate(options: {
    system: string;
    user: string;
    maxTokens?: number;
    onChunk?: (text: string) => void;
    signal?: AbortSignal;
  }): Promise<string> {
    const start = Date.now();
    const stream = await this.client.messages.stream({
      model: 'claude-sonnet-4-5',
      max_tokens: options.maxTokens ?? 4096,
      system: options.system,
      messages: [{ role: 'user', content: options.user }],
    });

    if (options.signal) {
      options.signal.addEventListener('abort', () => {
        void stream.abort();
      });
    }

    let fullText = '';
    for await (const chunk of stream) {
      if (chunk.type === 'content_block_delta' && chunk.delta.type === 'text_delta') {
        fullText += chunk.delta.text;
        options.onChunk?.(chunk.delta.text);
      }
    }

    const durationMs = Date.now() - start;
    console.info(`[claude] duration=${durationMs}ms chars=${fullText.length}`);
    return fullText;
  }

  async generateJSON<T>(options: {
    system: string;
    user: string;
    maxTokens?: number;
    signal?: AbortSignal;
  }): Promise<T> {
    const raw = await this.generate(options);
    const cleaned = raw.replace(/^```json\n?/m, '').replace(/\n?```$/m, '').trim();
    return JSON.parse(cleaned) as T;
  }
}
