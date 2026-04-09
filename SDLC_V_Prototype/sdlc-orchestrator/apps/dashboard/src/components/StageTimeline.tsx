import { CheckCircle2, CircleDot, Loader2, XCircle } from 'lucide-react';
import { StageKey, StageState } from '../store/pipeline.store';

interface StageTimelineProps {
  stages: Record<StageKey, StageState>;
}

const labels: Record<StageKey, string> = {
  sow: 'SOW Analysis',
  design: 'UI Design',
  stories: 'Stories + DevOps',
  code: 'Code Generation',
  tests: 'Playwright Tests',
};

const ordered: StageKey[] = ['sow', 'design', 'stories', 'code', 'tests'];

export function StageTimeline({ stages }: StageTimelineProps): JSX.Element {
  return (
    <section className="panel p-4">
      <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
        {ordered.map((key, idx) => {
          const stage = stages[key];
          const isActive = stage.status === 'running';
          return (
            <div key={key} className="flex flex-1 items-center gap-3">
              <div className={`rounded-lg border border-slate-700 px-3 py-2 ${isActive ? 'stage-pulse bg-cyan-900/40' : 'bg-slate-900/30'}`}>
                <div className="flex items-center gap-2 text-sm">
                  {stage.status === 'done' && <CheckCircle2 size={16} className="text-emerald-400" />}
                  {stage.status === 'pending' && <CircleDot size={16} className="text-slate-500" />}
                  {stage.status === 'running' && <Loader2 size={16} className="animate-spin text-amber-300" />}
                  {stage.status === 'error' && <XCircle size={16} className="text-rose-400" />}
                  <span>{labels[key]}</span>
                </div>
                <div className="mt-1 text-xs text-slate-300">{stage.percent}%</div>
              </div>
              {idx < ordered.length - 1 && <div className="hidden h-[2px] flex-1 bg-slate-700 lg:block" />}
            </div>
          );
        })}
      </div>
    </section>
  );
}
