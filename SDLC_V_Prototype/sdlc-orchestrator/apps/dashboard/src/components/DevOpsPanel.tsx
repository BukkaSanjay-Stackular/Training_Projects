import { DevOpsItem } from '../store/pipeline.store';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip } from 'recharts';

interface DevOpsPanelProps {
  org: string;
  project: string;
  items: DevOpsItem[];
}

export function DevOpsPanel({ org, project, items }: DevOpsPanelProps): JSX.Element {
  const bySprint = [1, 2, 3].map((sprint) => ({
    sprint: `S${sprint}`,
    count: items.filter((item) => item.sprint === sprint).length,
  }));

  return (
    <aside className="panel p-4">
      <h2 className="text-lg font-semibold">Azure DevOps</h2>
      <p className="mt-1 text-xs text-slate-400">{org} / {project}</p>
      <div className="mt-3 space-y-2 text-xs">
        {items.map((item) => (
          <div key={`${item.storyId}-${item.workItemId}`} className="rounded border border-slate-700 bg-slate-900/40 p-2">
            <div>#{item.workItemId} - {item.title}</div>
            <div className="text-slate-400">Sprint {item.sprint}</div>
            <a href={item.workItemUrl} target="_blank" rel="noreferrer" className="text-cyan-300 underline">Open Work Item</a>
          </div>
        ))}
      </div>
      <div className="mt-3 h-40 rounded bg-slate-950 p-2">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={bySprint}>
            <XAxis dataKey="sprint" stroke="#94a3b8" />
            <YAxis stroke="#94a3b8" />
            <Tooltip />
            <Area dataKey="count" stroke="#00b4d8" fill="#00b4d8" fillOpacity={0.2} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </aside>
  );
}
