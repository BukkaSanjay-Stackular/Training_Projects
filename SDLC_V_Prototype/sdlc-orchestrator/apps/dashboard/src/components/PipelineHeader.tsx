import { useEffect, useMemo, useState } from 'react';
import { Activity, Play, Square } from 'lucide-react';

interface PipelineHeaderProps {
  projectName: string;
  runId: string | null;
  isRunning: boolean;
  connected: boolean;
  startedAt: number | null;
  onRun: () => void;
  onCancel: () => void;
}

export function PipelineHeader(props: PipelineHeaderProps): JSX.Element {
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    if (!props.startedAt || !props.isRunning) {
      setElapsed(0);
      return;
    }

    const timer = setInterval(() => {
      setElapsed(Math.floor((Date.now() - props.startedAt!) / 1000));
    }, 1000);

    return () => clearInterval(timer);
  }, [props.startedAt, props.isRunning]);

  const elapsedText = useMemo(() => {
    const mins = Math.floor(elapsed / 60)
      .toString()
      .padStart(2, '0');
    const secs = (elapsed % 60).toString().padStart(2, '0');
    return `${mins}:${secs}`;
  }, [elapsed]);

  return (
    <header className="panel flex flex-col gap-4 p-5 md:flex-row md:items-center md:justify-between">
      <div>
        <p className="text-xs uppercase tracking-widest text-cyan-300">SDLC AI Orchestrator</p>
        <h1 className="mt-1 text-2xl font-semibold">{props.projectName}</h1>
        <p className="mono mt-2 text-xs text-slate-300">Run ID: {props.runId ?? 'Not started'} | Elapsed: {elapsedText}</p>
      </div>
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 rounded-full border border-slate-700 px-3 py-2 text-xs">
          <Activity size={14} className={props.connected ? 'text-emerald-400' : 'text-rose-400'} />
          <span>{props.connected ? 'SSE Connected' : 'Disconnected'}</span>
        </div>
        {props.isRunning ? (
          <button
            data-testid="app-cancel-pipeline"
            className="stage-pulse inline-flex items-center gap-2 rounded-full bg-rose-500 px-5 py-2 text-sm font-semibold text-white"
            onClick={props.onCancel}
          >
            <Square size={16} /> Cancel
          </button>
        ) : (
          <button
            data-testid="app-run-pipeline"
            className="inline-flex items-center gap-2 rounded-full bg-cyan-500 px-5 py-2 text-sm font-semibold text-black transition hover:bg-cyan-400"
            onClick={props.onRun}
          >
            <Play size={16} /> Run Pipeline
          </button>
        )}
      </div>
    </header>
  );
}
