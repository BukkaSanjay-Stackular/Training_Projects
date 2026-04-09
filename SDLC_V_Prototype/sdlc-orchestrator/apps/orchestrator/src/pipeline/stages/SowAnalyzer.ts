import { ClaudeClient } from '../../integrations/ClaudeClient.js';
import { PipelineContext, SowAnalysis } from '../PipelineEvent.js';
import { withRetry } from './retry.js';

const SOW_SYSTEM_PROMPT = `You are a senior business analyst. Parse the provided Statement of Work and extract:
- projectName: string
- clientName: string
- summary: string (2-3 sentences)
- features: Array<{ id, title, description, priority: 'P0'|'P1'|'P2', complexity: 'low'|'medium'|'high' }>
- actors: Array<{ role, description }>
- technicalRequirements: string[]
- apiRequired: boolean
- estimatedSprints: number

Respond ONLY with valid JSON. No markdown, no explanation.`;

export class SowAnalyzer {
  constructor(private readonly claude: ClaudeClient) {}

  async run(
    context: PipelineContext,
    options: {
      emit: (message: string, level?: 'info' | 'success' | 'warning' | 'error', data?: Record<string, unknown>) => void;
      signal?: AbortSignal;
    },
  ): Promise<SowAnalysis> {
    options.emit('sow:parsing');

    const generate = async (extraUserPrefix?: string): Promise<SowAnalysis> =>
      this.claude.generateJSON<SowAnalysis>({
        system: SOW_SYSTEM_PROMPT,
        user: `${extraUserPrefix ?? ''}\nSOW:\n${context.sowText}`,
        signal: options.signal,
      });

    const analysis = await withRetry(async () => {
      try {
        return await generate();
      } catch {
        return generate('The previous response was not valid JSON. Return ONLY the JSON, nothing else.');
      }
    });

    options.emit('sow:extracted', 'success', { percent: 80, featureCount: analysis.features.length });
    options.emit('sow:complete', 'success', { percent: 100 });
    return analysis;
  }
}
