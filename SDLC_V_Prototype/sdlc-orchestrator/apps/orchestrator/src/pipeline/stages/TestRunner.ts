import fs from 'node:fs';
import path from 'node:path';
import { v4 as uuidv4 } from 'uuid';
import { execa } from 'execa';
import { AppDatabase } from '../../db/Database.js';
import { ClaudeClient } from '../../integrations/ClaudeClient.js';
import { FileSystemService } from '../../integrations/FileSystem.js';
import { PipelineContext, TestResult } from '../PipelineEvent.js';
import { withRetry } from './retry.js';

interface PlaywrightReportTest {
  title: string;
  outcome: 'expected' | 'unexpected' | 'skipped' | 'flaky';
  duration: number;
}

interface PlaywrightReportSuite {
  title?: string;
  specs?: Array<{ title: string; tests: PlaywrightReportTest[] }>;
  suites?: PlaywrightReportSuite[];
}

interface PlaywrightJSONReport {
  suites?: PlaywrightReportSuite[];
}

export class TestRunner {
  constructor(
    private readonly claude: ClaudeClient,
    private readonly fsService: FileSystemService,
    private readonly db: AppDatabase,
  ) {}

  async run(
    context: PipelineContext,
    options: {
      testsDir: string;
      workspaceRoot: string;
      emit: (message: string, level?: 'info' | 'success' | 'warning' | 'error', data?: Record<string, unknown>) => void;
      signal?: AbortSignal;
    },
  ): Promise<TestResult[]> {
    const stories = context.stories ?? [];
    options.emit('tests:generating');

    this.fsService.ensureDir(options.testsDir);

    for (const story of stories) {
      const featureName = story.title.replace(/[^a-zA-Z0-9]/g, '');
      const testCode = await withRetry(() =>
        this.claude.generate({
          system: 'You are a senior QA engineer specializing in Playwright E2E testing. Output ONLY TypeScript code.',
          user: `Given this user story, generate a complete Playwright test spec:\nUser Story: ${JSON.stringify(story)}\nApp base URL: http://localhost:5173\nAvailable selectors (inferred from components): app-run-pipeline, sow-input, stage-card, code-file-item\nRules:\n- Use @playwright/test\n- Use page object model pattern\n- Test happy path AND at least 2 edge cases\n- Use data-testid attributes for selectors (format: data-testid=\"component-action\")\n- Include beforeEach setup and afterEach cleanup\n- Realistic test data\nOutput ONLY the TypeScript test code.\nTemplate class: ${featureName}Page`,
          signal: options.signal,
        }),
      );

      const fileName = `${story.id}.spec.ts`;
      const filePath = path.join(options.testsDir, fileName);
      this.fsService.writeFile(filePath, testCode);

      this.db.addArtifact({
        id: uuidv4(),
        runId: context.runId,
        type: 'test_file',
        path: path.relative(options.workspaceRoot, filePath),
        preview: testCode.slice(0, 500),
        metadata: { storyId: story.id },
      });
    }

    options.emit('tests:files:ready', 'success', { total: stories.length });
    options.emit('tests:running');

    let reportText = '';
    try {
      const result = await execa(
        'npx',
        ['playwright', 'test', '--reporter=json'],
        {
          cwd: options.workspaceRoot,
          env: {
            ...process.env,
            BASE_URL: 'http://localhost:5173',
            PLAYWRIGHT_BROWSERS_PATH: '0',
          },
          reject: false,
        },
      );
      reportText = result.stdout;
    } catch (error) {
      options.emit('tests:run:error', 'warning', {
        errorMessage: error instanceof Error ? error.message : 'Playwright execution failed',
      });
    }

    const jsonPath = path.join(options.workspaceRoot, 'playwright-results', 'report.json');
    if (!reportText && fs.existsSync(jsonPath)) {
      reportText = fs.readFileSync(jsonPath, 'utf8');
    }

    const parsed = reportText ? (JSON.parse(reportText) as PlaywrightJSONReport) : { suites: [] };
    const testResults = this.flattenReport(parsed);

    for (const result of testResults) {
      options.emit(`test:result:${result.testName}`, result.testStatus === 'fail' ? 'error' : 'success', {
        testName: result.testName,
        testStatus: result.testStatus,
        durationMs: result.durationMs,
        errorMessage: result.errorMessage,
      });
    }

    this.db.storeTestResults(context.runId, testResults);
    options.emit('tests:complete', 'success', { total: testResults.length });
    return testResults;
  }

  private flattenReport(report: PlaywrightJSONReport): TestResult[] {
    const results: TestResult[] = [];
    const walk = (suite: PlaywrightReportSuite): void => {
      if (suite.specs) {
        for (const spec of suite.specs) {
          for (const test of spec.tests) {
            const status: TestResult['testStatus'] =
              test.outcome === 'expected'
                ? 'pass'
                : test.outcome === 'skipped'
                  ? 'skip'
                  : 'fail';
            results.push({
              testName: spec.title,
              testStatus: status,
              durationMs: test.duration,
              file: suite.title,
              errorMessage: status === 'fail' ? 'Playwright reported unexpected result.' : undefined,
            });
          }
        }
      }

      if (suite.suites) {
        for (const child of suite.suites) {
          walk(child);
        }
      }
    };

    for (const suite of report.suites ?? []) {
      walk(suite);
    }

    return results;
  }
}
