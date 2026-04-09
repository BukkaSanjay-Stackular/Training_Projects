import Database from 'better-sqlite3';
import fs from 'node:fs';
import path from 'node:path';
import { PipelineEvent, TestResult, UserStory } from '../pipeline/PipelineEvent.js';

export interface RunRecord {
  id: string;
  created_at: string;
  status: 'pending' | 'running' | 'complete' | 'failed';
  sow_text: string;
  project_name: string | null;
  project_slug: string | null;
  completed_at: string | null;
  error_message: string | null;
}

export class AppDatabase {
  private db: Database.Database;

  constructor() {
    const dbDir = path.resolve(process.cwd(), '.data');
    fs.mkdirSync(dbDir, { recursive: true });
    this.db = new Database(path.join(dbDir, 'orchestrator.db'));
    this.db.pragma('journal_mode = WAL');
    this.init();
  }

  private init(): void {
    this.db.exec(`
      CREATE TABLE IF NOT EXISTS runs (
        id TEXT PRIMARY KEY,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'pending',
        sow_text TEXT NOT NULL,
        project_name TEXT,
        project_slug TEXT,
        completed_at DATETIME,
        error_message TEXT
      );

      CREATE TABLE IF NOT EXISTS artifacts (
        id TEXT PRIMARY KEY,
        run_id TEXT NOT NULL REFERENCES runs(id),
        type TEXT NOT NULL,
        path TEXT,
        content_preview TEXT,
        metadata TEXT,
        azure_work_item_id INTEGER,
        azure_work_item_url TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
      );

      CREATE TABLE IF NOT EXISTS events (
        id TEXT PRIMARY KEY,
        run_id TEXT NOT NULL REFERENCES runs(id),
        event_json TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
      );
    `);
  }

  createRun(runId: string, sowText: string, projectSlug: string): void {
    const stmt = this.db.prepare(
      'INSERT INTO runs (id, sow_text, project_slug, status) VALUES (?, ?, ?, ?)',
    );
    stmt.run(runId, sowText, projectSlug, 'pending');
  }

  updateRunStatus(
    runId: string,
    status: 'pending' | 'running' | 'complete' | 'failed',
    options?: { projectName?: string; errorMessage?: string; completed?: boolean },
  ): void {
    const projectName = options?.projectName ?? null;
    const errorMessage = options?.errorMessage ?? null;
    const completedAt = options?.completed ? new Date().toISOString() : null;
    const stmt = this.db.prepare(
      `UPDATE runs
       SET status = ?,
           project_name = COALESCE(?, project_name),
           error_message = COALESCE(?, error_message),
           completed_at = COALESCE(?, completed_at)
       WHERE id = ?`,
    );
    stmt.run(status, projectName, errorMessage, completedAt, runId);
  }

  addEvent(event: PipelineEvent): void {
    const stmt = this.db.prepare('INSERT INTO events (id, run_id, event_json) VALUES (?, ?, ?)');
    stmt.run(event.id, event.runId, JSON.stringify(event));
  }

  addArtifact(params: {
    id: string;
    runId: string;
    type: 'story' | 'ui_screen' | 'code_file' | 'test_file' | 'test_result';
    path?: string;
    preview?: string;
    metadata?: Record<string, unknown>;
    azureWorkItemId?: number;
    azureWorkItemUrl?: string;
  }): void {
    const stmt = this.db.prepare(
      `INSERT INTO artifacts
       (id, run_id, type, path, content_preview, metadata, azure_work_item_id, azure_work_item_url)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
    );
    stmt.run(
      params.id,
      params.runId,
      params.type,
      params.path ?? null,
      params.preview ?? null,
      params.metadata ? JSON.stringify(params.metadata) : null,
      params.azureWorkItemId ?? null,
      params.azureWorkItemUrl ?? null,
    );
  }

  listRuns(): RunRecord[] {
    const stmt = this.db.prepare('SELECT * FROM runs ORDER BY created_at DESC');
    return stmt.all() as RunRecord[];
  }

  getRun(runId: string): RunRecord | undefined {
    const stmt = this.db.prepare('SELECT * FROM runs WHERE id = ?');
    return stmt.get(runId) as RunRecord | undefined;
  }

  getRunEvents(runId: string): PipelineEvent[] {
    const stmt = this.db.prepare('SELECT event_json FROM events WHERE run_id = ? ORDER BY created_at ASC');
    const rows = stmt.all(runId) as Array<{ event_json: string }>;
    return rows.map((row) => JSON.parse(row.event_json) as PipelineEvent);
  }

  getArtifacts(runId: string, type?: string): Array<Record<string, unknown>> {
    if (type) {
      const stmt = this.db.prepare('SELECT * FROM artifacts WHERE run_id = ? AND type = ? ORDER BY created_at ASC');
      return stmt.all(runId, type) as Array<Record<string, unknown>>;
    }
    const stmt = this.db.prepare('SELECT * FROM artifacts WHERE run_id = ? ORDER BY created_at ASC');
    return stmt.all(runId) as Array<Record<string, unknown>>;
  }

  storeStories(runId: string, stories: UserStory[]): void {
    for (const story of stories) {
      this.addArtifact({
        id: `${runId}-${story.id}`,
        runId,
        type: 'story',
        preview: story.title,
        metadata: story as unknown as Record<string, unknown>,
        azureWorkItemId: story.azureWorkItemId,
        azureWorkItemUrl: story.azureWorkItemUrl,
      });
    }
  }

  storeTestResults(runId: string, results: TestResult[]): void {
    for (const result of results) {
      this.addArtifact({
        id: `${runId}-test-${result.testName}`,
        runId,
        type: 'test_result',
        preview: `${result.testStatus}: ${result.testName}`,
        metadata: result as unknown as Record<string, unknown>,
      });
    }
  }
}
