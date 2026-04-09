import { Router } from 'express';
import { v4 as uuidv4 } from 'uuid';
import { AppDatabase } from '../db/Database.js';
import { Pipeline } from '../pipeline/Pipeline.js';

export function buildPipelineRouter(params: {
  db: AppDatabase;
  pipeline: Pipeline;
  addClient: (runId: string, res: import('express').Response) => () => void;
}): Router {
  const router = Router();

  router.post('/run', (req, res) => {
    const sowText = req.body?.sow;
    if (typeof sowText !== 'string' || sowText.trim().length === 0) {
      return res.status(400).json({ error: 'sow is required' });
    }

    const runId = uuidv4();
    params.pipeline.start(runId, sowText);
    return res.status(202).json({ runId });
  });

  router.get('/stream/:runId', (req, res) => {
    const runId = req.params.runId;
    res.setHeader('Content-Type', 'text/event-stream');
    res.setHeader('Cache-Control', 'no-cache');
    res.setHeader('Connection', 'keep-alive');
    res.setHeader('Access-Control-Allow-Origin', '*');

    res.write(': connected\n\n');
    const keepAlive = setInterval(() => {
      res.write(': keepalive\n\n');
    }, 15000);

    for (const event of params.db.getRunEvents(runId)) {
      res.write(`data: ${JSON.stringify(event)}\n\n`);
    }

    const remove = params.addClient(runId, res);
    req.on('close', () => {
      clearInterval(keepAlive);
      remove();
    });
  });

  router.get('/runs', (_req, res) => {
    return res.json({ runs: params.db.listRuns() });
  });

  router.get('/run/:runId', (req, res) => {
    const run = params.db.getRun(req.params.runId);
    if (!run) {
      return res.status(404).json({ error: 'Run not found' });
    }

    return res.json({
      run,
      events: params.db.getRunEvents(req.params.runId),
      artifacts: params.db.getArtifacts(req.params.runId),
    });
  });

  router.delete('/run/:runId', (req, res) => {
    const cancelled = params.pipeline.cancel(req.params.runId);
    if (!cancelled) {
      return res.status(404).json({ error: 'Run not active' });
    }
    return res.json({ cancelled: true });
  });

  return router;
}
