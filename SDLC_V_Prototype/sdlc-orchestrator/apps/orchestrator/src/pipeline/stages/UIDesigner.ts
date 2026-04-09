import path from 'node:path';
import { v4 as uuidv4 } from 'uuid';
import { ClaudeClient } from '../../integrations/ClaudeClient.js';
import { FileSystemService } from '../../integrations/FileSystem.js';
import { AppDatabase } from '../../db/Database.js';
import { PipelineContext } from '../PipelineEvent.js';
import { withRetry } from './retry.js';

const UI_PROMPT = `You are a senior UI/UX designer and frontend engineer. Based on this project spec,
generate a complete, self-contained HTML file with embedded CSS that shows the main
dashboard/home screen of this application.

Requirements:
- Dark theme, professional aesthetic
- Use only vanilla HTML + CSS (no external dependencies)
- Include a navigation bar, key metric cards, and the primary data view
- Make it look production-ready, not like a wireframe
- Inline all CSS in a <style> tag
- Output ONLY the HTML. No explanation, no markdown.

Project spec: {sowJson}
Screen to generate: {screenName}`;

const SCREEN_FILES = ['dashboard', 'create-item', 'list-view', 'login'] as const;

export class UIDesigner {
  constructor(
    private readonly claude: ClaudeClient,
    private readonly fsService: FileSystemService,
    private readonly db: AppDatabase,
  ) {}

  async run(
    context: PipelineContext,
    options: {
      outputDir: string;
      emit: (message: string, level?: 'info' | 'success' | 'warning' | 'error', data?: Record<string, unknown>) => void;
      signal?: AbortSignal;
    },
  ): Promise<string[]> {
    if (!context.sowAnalysis) {
      throw new Error('SOW analysis is required before UI generation');
    }

    const root = path.join(options.outputDir, 'ui', context.runId, context.projectSlug);
    this.fsService.ensureDir(root);
    const writtenFiles: string[] = [];

    for (let i = 0; i < SCREEN_FILES.length; i += 1) {
      const screenName = SCREEN_FILES[i];
      options.emit(`ui:generating:${screenName}`, 'info', {
        current: i + 1,
        total: SCREEN_FILES.length,
        percent: Math.round(((i + 1) / SCREEN_FILES.length) * 100),
      });

      const html = await withRetry(() =>
        this.claude.generate({
          system: UI_PROMPT,
          user: `Project spec: ${JSON.stringify(context.sowAnalysis)}\nScreen to generate: ${screenName}\nOutput ONLY HTML.`,
          signal: options.signal,
        }),
      );

      const filePath = path.join(root, `${screenName}.html`);
      this.fsService.writeFile(filePath, html);
      writtenFiles.push(filePath);

      this.db.addArtifact({
        id: uuidv4(),
        runId: context.runId,
        type: 'ui_screen',
        path: path.relative(options.outputDir, filePath),
        preview: html.slice(0, 500),
        metadata: { screenName },
      });

      options.emit('ui:screen:complete', 'success', {
        artifactType: 'ui_screen',
        artifactPath: path.relative(options.outputDir, filePath),
        preview: html.slice(0, 500),
      });
    }

    options.emit('ui:all:complete', 'success', { total: writtenFiles.length, percent: 100 });
    return writtenFiles;
  }
}
