import path from 'node:path';
import { v4 as uuidv4 } from 'uuid';
import { AppDatabase } from '../db/Database.js';
import { AzureDevOpsClient } from '../integrations/AzureDevOps.js';
import { ClaudeClient } from '../integrations/ClaudeClient.js';
import { FileSystemService } from '../integrations/FileSystem.js';
import { PipelineContext, PipelineEvent, StageName } from './PipelineEvent.js';
import { CodeGenerator } from './stages/CodeGenerator.js';
import { SowAnalyzer } from './stages/SowAnalyzer.js';
import { StoryGenerator } from './stages/StoryGenerator.js';
import { TestRunner } from './stages/TestRunner.js';
import { UIDesigner } from './stages/UIDesigner.js';

interface PipelineConfig {
  outputDir: string;
  testsDir: string;
  workspaceRoot: string;
}

export class Pipeline {
  private readonly activeControllers = new Map<string, AbortController>();

  private readonly sowAnalyzer: SowAnalyzer;
  private readonly uiDesigner: UIDesigner;
  private readonly storyGenerator: StoryGenerator;
  private readonly codeGenerator: CodeGenerator;
  private readonly testRunner: TestRunner;

  constructor(
    private readonly db: AppDatabase,
    private readonly claude: ClaudeClient,
    private readonly devops: AzureDevOpsClient,
    private readonly fsService: FileSystemService,
    private readonly config: PipelineConfig,
    private readonly onEvent: (event: PipelineEvent) => void,
  ) {
    this.sowAnalyzer = new SowAnalyzer(this.claude);
    this.uiDesigner = new UIDesigner(this.claude, this.fsService, this.db);
    this.storyGenerator = new StoryGenerator(this.claude, this.devops, this.db);
    this.codeGenerator = new CodeGenerator(this.claude, this.fsService, this.db);
    this.testRunner = new TestRunner(this.claude, this.fsService, this.db);
  }

  start(runId: string, sowText: string): void {
    const projectSlug = this.slugify(this.extractProjectName(sowText));
    const controller = new AbortController();
    this.activeControllers.set(runId, controller);
    this.db.createRun(runId, sowText, projectSlug);

    void this.runPipeline({
      runId,
      sowText,
      projectSlug,
    }, controller.signal).finally(() => {
      this.activeControllers.delete(runId);
    });
  }

  cancel(runId: string): boolean {
    const controller = this.activeControllers.get(runId);
    if (!controller) {
      return false;
    }
    controller.abort();
    this.emit(runId, 'complete', 'error', 'Pipeline cancelled by user', 'error');
    this.db.updateRunStatus(runId, 'failed', { errorMessage: 'Cancelled by user', completed: true });
    return true;
  }

  private async runPipeline(context: PipelineContext, signal: AbortSignal): Promise<void> {
    try {
      this.db.updateRunStatus(context.runId, 'running');

      this.emit(context.runId, 'sow', 'stage_change', 'Stage changed: sow', 'info');
      context.sowAnalysis = await this.sowAnalyzer.run(context, {
        signal,
        emit: (message, level = 'info', data) => this.emit(context.runId, 'sow', 'progress', message, level, data),
      });
      this.db.updateRunStatus(context.runId, 'running', { projectName: context.sowAnalysis.projectName });

      this.emit(context.runId, 'design', 'stage_change', 'Stage changed: design', 'info');
      context.uiScreens = await this.uiDesigner.run(context, {
        outputDir: this.config.outputDir,
        signal,
        emit: (message, level = 'info', data) => this.emit(context.runId, 'design', 'progress', message, level, data),
      });

      this.emit(context.runId, 'stories', 'stage_change', 'Stage changed: stories', 'info');
      context.stories = await this.storyGenerator.run(context, {
        signal,
        emit: (message, level = 'info', data) => this.emit(context.runId, 'stories', 'progress', message, level, data),
      });

      this.emit(context.runId, 'code', 'stage_change', 'Stage changed: code', 'info');
      context.generatedCodeRoot = await this.codeGenerator.run(context, {
        outputDir: this.config.outputDir,
        signal,
        emit: (message, level = 'info', data) => this.emit(context.runId, 'code', 'progress', message, level, data),
      });

      this.emit(context.runId, 'tests', 'stage_change', 'Stage changed: tests', 'info');
      context.testResults = await this.testRunner.run(context, {
        testsDir: this.config.testsDir,
        workspaceRoot: this.config.workspaceRoot,
        signal,
        emit: (message, level = 'info', data) => this.emit(context.runId, 'tests', 'progress', message, level, data),
      });

      this.db.updateRunStatus(context.runId, 'complete', { completed: true });
      this.emit(context.runId, 'complete', 'stage_change', 'Pipeline complete', 'success');
    } catch (error) {
      const aborted = signal.aborted;
      const message =
        aborted
          ? 'Pipeline aborted'
          : error instanceof Error
            ? error.message
            : 'Pipeline failed unexpectedly';
      this.db.updateRunStatus(context.runId, 'failed', { errorMessage: message, completed: true });
      this.emit(context.runId, 'complete', 'error', message, aborted ? 'warning' : 'error');
    }
  }

  private emit(
    runId: string,
    stage: StageName,
    type: PipelineEvent['type'],
    message: string,
    level: PipelineEvent['level'],
    data?: Record<string, unknown>,
  ): void {
    const event: PipelineEvent = {
      id: uuidv4(),
      runId,
      timestamp: new Date().toISOString(),
      stage,
      type,
      level,
      message,
      data,
    };
    this.db.addEvent(event);
    this.onEvent(event);
  }

  private extractProjectName(sowText: string): string {
    const match = sowText.match(/Project:\s*(.+)$/im);
    return match?.[1]?.trim() ?? `project-${Date.now()}`;
  }

  private slugify(value: string): string {
    return value
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/(^-|-$)/g, '');
  }
}
