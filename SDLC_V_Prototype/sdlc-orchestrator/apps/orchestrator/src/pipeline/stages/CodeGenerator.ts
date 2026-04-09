import path from 'node:path';
import { v4 as uuidv4 } from 'uuid';
import { AppDatabase } from '../../db/Database.js';
import { ClaudeClient } from '../../integrations/ClaudeClient.js';
import { FileSystemService } from '../../integrations/FileSystem.js';
import { GeneratedFileManifest, PipelineContext } from '../PipelineEvent.js';
import { withRetry } from './retry.js';

const MANIFEST_PROMPT = `You are a senior full-stack engineer. Based on this SOW and these UI designs,
produce a JSON manifest of all files that need to be created for a production
React + TypeScript + Node.js application.

Format:
{
  "files": [
    {
      "path": "src/components/TaskCard.tsx",
      "description": "Task card component showing title, priority, assignee",
      "dependencies": ["react", "lucide-react"],
      "prompt": "Generate a complete React TypeScript component for..."
    }
  ]
}

Prioritize: types/interfaces first, then utils, then components, then pages, then API.
Output ONLY valid JSON.`;

const MINIMUM_FILES: GeneratedFileManifest['files'] = [
  { path: 'src/types/index.ts', description: 'Core shared app types', dependencies: [], prompt: 'Generate strict TypeScript types for entities and DTOs.' },
  { path: 'src/api/client.ts', description: 'HTTP API client', dependencies: [], prompt: 'Generate fetch-based API client with typed methods.' },
  { path: 'src/store/appStore.ts', description: 'Zustand app store', dependencies: ['zustand'], prompt: 'Generate Zustand store with actions and typed state.' },
  { path: 'src/App.tsx', description: 'Main App component', dependencies: ['react'], prompt: 'Generate app shell and routing layout without external router.' },
  { path: 'src/main.tsx', description: 'React entrypoint', dependencies: ['react', 'react-dom'], prompt: 'Generate strict mode React bootstrap.' },
  { path: 'server/index.ts', description: 'Express API entrypoint', dependencies: ['express'], prompt: 'Generate Express server bootstrap with JSON middleware.' },
  { path: 'server/routes/main.ts', description: 'Main routes file', dependencies: ['express'], prompt: 'Generate example route handlers.' },
  { path: 'package.json', description: 'Generated app package', dependencies: [], prompt: 'Generate npm package with scripts for dev and build.' },
  { path: 'vite.config.ts', description: 'Vite config file', dependencies: ['vite'], prompt: 'Generate Vite config with proxy to backend.' },
  { path: 'tailwind.config.ts', description: 'Tailwind config file', dependencies: ['tailwindcss'], prompt: 'Generate Tailwind configuration.' },
];

export class CodeGenerator {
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
  ): Promise<string> {
    if (!context.sowAnalysis || !context.uiScreens) {
      throw new Error('SOW analysis and UI screens are required before code generation');
    }

    const appRoot = path.join(options.outputDir, 'app', context.runId, context.projectSlug);
    this.fsService.ensureDir(appRoot);

    const uiFiles = context.uiScreens
      .map((filePath) => ({ path: filePath, content: this.fsService.readFile(filePath) }))
      .map((item) => `${path.basename(item.path)}\n${item.content.slice(0, 8000)}`)
      .join('\n\n');

    const manifest = await withRetry(async () => {
      try {
        return await this.claude.generateJSON<GeneratedFileManifest>({
          system: MANIFEST_PROMPT,
          user: `SOW: ${JSON.stringify(context.sowAnalysis)}\nUI Designs: ${uiFiles}`,
          signal: options.signal,
        });
      } catch {
        return this.claude.generateJSON<GeneratedFileManifest>({
          system: MANIFEST_PROMPT,
          user: `The previous response was not valid JSON. Return ONLY the JSON, nothing else. SOW: ${JSON.stringify(context.sowAnalysis)}\nUI Designs: ${uiFiles}`,
          signal: options.signal,
        });
      }
    });

    const mergedFiles = [...manifest.files];
    for (const minimum of MINIMUM_FILES) {
      if (!mergedFiles.some((f) => f.path === minimum.path)) {
        mergedFiles.push(minimum);
      }
    }

    options.emit('code:manifest:ready', 'success', { total: mergedFiles.length });

    let typeContext = '';
    for (let i = 0; i < mergedFiles.length; i += 1) {
      const file = mergedFiles[i];
      options.emit(`code:generating:${file.path}`, 'info', {
        current: i + 1,
        total: mergedFiles.length,
        percent: Math.round(((i + 1) / mergedFiles.length) * 100),
      });

      try {
        const code = await withRetry(() =>
          this.claude.generate({
            system: 'Generate complete production-ready code. Output ONLY code. No markdown.',
            user: `Generate the complete, production-ready TypeScript code for: ${file.path}\nDescription: ${file.description}\nContext: ${typeContext.slice(0, 8000)}\nUI snippets: ${uiFiles.slice(0, 12000)}\nRules:\n- No placeholder comments like // implement this\n- Full working implementation\n- TypeScript strict mode compatible\n- Export all types that other files will need\n- Import only from: react, ${file.dependencies.join(', ')}\nOutput ONLY the code. No markdown fences, no explanation.`,
            signal: options.signal,
          }),
        );

        const absoluteFile = path.join(appRoot, file.path);
        this.fsService.writeFile(absoluteFile, code);

        if (file.path.endsWith('src/types/index.ts')) {
          typeContext = code;
        }

        this.db.addArtifact({
          id: uuidv4(),
          runId: context.runId,
          type: 'code_file',
          path: path.relative(options.outputDir, absoluteFile),
          preview: code.slice(0, 500),
          metadata: { description: file.description },
        });

        options.emit(`code:file:written:${file.path}`, 'success', {
          artifactType: 'code_file',
          artifactPath: path.relative(options.outputDir, absoluteFile),
          preview: code.slice(0, 500),
        });
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown file generation error';
        options.emit(`code:file:error:${file.path}`, 'error', { errorMessage });
      }
    }

    options.emit('code:complete', 'success', { percent: 100 });
    return appRoot;
  }
}
