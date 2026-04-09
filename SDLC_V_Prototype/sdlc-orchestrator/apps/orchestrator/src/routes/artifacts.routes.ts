import fs from 'node:fs';
import path from 'node:path';
import { Router } from 'express';
import { AppDatabase } from '../db/Database.js';
import { FileSystemService } from '../integrations/FileSystem.js';

export function buildArtifactsRouter(params: {
  db: AppDatabase;
  fsService: FileSystemService;
  outputDir: string;
  testsDir: string;
}): Router {
  const router = Router();

  router.get('/:runId/stories', (req, res) => {
    const rows = params.db.getArtifacts(req.params.runId, 'story');
    return res.json({ stories: rows });
  });

  router.get('/:runId/ui-screens', (req, res) => {
    const rows = params.db.getArtifacts(req.params.runId, 'ui_screen');
    return res.json({ screens: rows });
  });

  router.get('/:runId/ui-screens/:id', (req, res) => {
    const rows = params.db.getArtifacts(req.params.runId, 'ui_screen');
    const item = rows.find((row) => String(row.id) === req.params.id);
    if (!item) {
      return res.status(404).send('Not found');
    }

    const relPath = item.path;
    if (typeof relPath !== 'string') {
      return res.status(400).send('Invalid artifact path');
    }

    const filePath = path.join(params.outputDir, relPath);
    if (!fs.existsSync(filePath)) {
      return res.status(404).send('File not found');
    }

    return res.type('text/html').send(fs.readFileSync(filePath, 'utf8'));
  });

  router.get('/:runId/code-files', (req, res) => {
    const rows = params.db.getArtifacts(req.params.runId, 'code_file');
    return res.json({ files: rows });
  });

  router.get('/:runId/code-files/*path', (req, res) => {
    const rawPath = req.params.path;
    const requestedPath = Array.isArray(rawPath) ? rawPath.join('/') : rawPath;
    if (!requestedPath) {
      return res.status(400).send('Path required');
    }

    const filePath = path.join(params.outputDir, requestedPath);
    if (!fs.existsSync(filePath)) {
      return res.status(404).send('File not found');
    }

    return res.type('text/plain').send(fs.readFileSync(filePath, 'utf8'));
  });

  router.get('/:runId/test-results', (req, res) => {
    const rows = params.db.getArtifacts(req.params.runId, 'test_result');
    return res.json({ testResults: rows });
  });

  return router;
}
