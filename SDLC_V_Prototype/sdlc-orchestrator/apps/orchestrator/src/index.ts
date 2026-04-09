import path from 'node:path';
import dotenv from 'dotenv';
import cors from 'cors';
import express, { Response } from 'express';
import { AppDatabase } from './db/Database.js';
import { AzureDevOpsClient } from './integrations/AzureDevOps.js';
import { ClaudeClient } from './integrations/ClaudeClient.js';
import { FileSystemService } from './integrations/FileSystem.js';
import { Pipeline } from './pipeline/Pipeline.js';
import { PipelineEvent } from './pipeline/PipelineEvent.js';
import { buildArtifactsRouter } from './routes/artifacts.routes.js';
import { buildPipelineRouter } from './routes/pipeline.routes.js';

dotenv.config({ path: path.resolve(process.cwd(), '../../.env') });

type ClientMap = Map<string, Set<Response>>;

const app = express();
const port = Number(process.env.PORT ?? 3001);
const workspaceRoot = path.resolve(process.cwd(), '../..');
const outputDir = path.resolve(workspaceRoot, process.env.GENERATED_OUTPUT_DIR ?? 'generated');
const testsDir = path.resolve(workspaceRoot, process.env.PLAYWRIGHT_TESTS_DIR ?? 'playwright-tests');

const db = new AppDatabase();
const claude = new ClaudeClient();
const devops = new AzureDevOpsClient();
const fsService = new FileSystemService();
const clients: ClientMap = new Map();

const broadcast = (event: PipelineEvent): void => {
  const subscribers = clients.get(event.runId);
  if (!subscribers) {
    return;
  }
  const payload = `data: ${JSON.stringify(event)}\n\n`;
  for (const client of subscribers) {
    client.write(payload);
  }
};

const pipeline = new Pipeline(
  db,
  claude,
  devops,
  fsService,
  {
    outputDir,
    testsDir,
    workspaceRoot,
  },
  broadcast,
);

app.use(cors());
app.use(express.json({ limit: '4mb' }));

const addClient = (runId: string, res: Response): (() => void) => {
  const set = clients.get(runId) ?? new Set<Response>();
  set.add(res);
  clients.set(runId, set);
  return () => {
    const active = clients.get(runId);
    if (!active) {
      return;
    }
    active.delete(res);
    if (active.size === 0) {
      clients.delete(runId);
    }
  };
};

app.use('/api/pipeline', buildPipelineRouter({ db, pipeline, addClient }));
app.use('/api/artifacts', buildArtifactsRouter({ db, fsService, outputDir, testsDir }));

app.get('/api/health', (_req, res) => {
  res.json({ ok: true, service: 'orchestrator' });
});

app.listen(port, () => {
  console.log(`Orchestrator API listening on http://localhost:${port}`);
});
