import { useEffect, useMemo, useState } from 'react';
import Prism from 'prismjs';
import 'prismjs/components/prism-typescript';
import { Copy } from 'lucide-react';
import { CodeFile } from '../store/pipeline.store';

interface CodeViewerProps {
  runId: string | null;
  files: CodeFile[];
}

export function CodeViewer({ runId, files }: CodeViewerProps): JSX.Element {
  const [selected, setSelected] = useState<string | null>(null);
  const [content, setContent] = useState('Select a generated file');

  const selectedFile = useMemo(() => files.find((f) => f.path === selected), [files, selected]);

  useEffect(() => {
    if (!runId || !selectedFile) {
      return;
    }
    const path = `app/${runId}/${selectedFile.path}`;
    fetch(`/api/artifacts/${runId}/code-files/${path}`)
      .then((res) => (res.ok ? res.text() : Promise.resolve(selectedFile.preview)))
      .then((text) => setContent(text));
  }, [runId, selectedFile]);

  const highlighted = useMemo(() => Prism.highlight(content, Prism.languages.typescript, 'typescript'), [content]);

  return (
    <section className="panel grid min-h-[420px] grid-cols-1 gap-3 p-4 md:grid-cols-[280px_1fr]">
      <aside className="rounded border border-slate-700 bg-slate-950 p-2">
        <h2 className="mb-2 text-sm font-semibold">Generated Files</h2>
        <div className="space-y-1 overflow-y-auto text-xs">
          {files.map((file) => (
            <button
              key={file.path}
              className={`flex w-full items-center justify-between rounded px-2 py-1 text-left ${selected === file.path ? 'bg-cyan-900/40' : 'hover:bg-slate-800'}`}
              onClick={() => setSelected(file.path)}
            >
              <span>{file.path}</span>
              <span>{file.status === 'done' ? '✓' : file.status === 'generating' ? '…' : '○'}</span>
            </button>
          ))}
        </div>
      </aside>
      <div className="rounded border border-slate-700 bg-slate-950">
        <div className="flex items-center justify-between border-b border-slate-800 px-3 py-2 text-xs">
          <span>{selected ?? 'No file selected'}</span>
          <button
            className="inline-flex items-center gap-1 rounded bg-slate-800 px-2 py-1"
            onClick={() => navigator.clipboard.writeText(content)}
          >
            <Copy size={12} /> Copy
          </button>
        </div>
        <pre className="mono m-0 max-h-[360px] overflow-auto p-3 text-xs" dangerouslySetInnerHTML={{ __html: highlighted }} />
        <div className="border-t border-slate-800 px-3 py-2 text-xs text-slate-300">
          total files: {files.length} | total lines: {files.reduce((sum, file) => sum + file.preview.split('\n').length, 0)} | language: TypeScript
        </div>
      </div>
    </section>
  );
}
