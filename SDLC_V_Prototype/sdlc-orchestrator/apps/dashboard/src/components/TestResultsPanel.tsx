import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, BarChart, Bar, XAxis, YAxis } from 'recharts';
import { TestResult } from '../store/pipeline.store';

interface TestResultsPanelProps {
  results: TestResult[];
}

export function TestResultsPanel({ results }: TestResultsPanelProps): JSX.Element {
  const passed = results.filter((result) => result.testStatus === 'pass').length;
  const failed = results.filter((result) => result.testStatus === 'fail').length;
  const skipped = results.filter((result) => result.testStatus === 'skip').length;
  const totalDuration = results.reduce((sum, result) => sum + result.durationMs, 0);

  const donutData = [
    { name: 'Pass', value: passed, color: '#06d6a0' },
    { name: 'Fail', value: failed, color: '#e94560' },
    { name: 'Skip', value: skipped, color: '#ffd166' },
  ];

  const coverage = [
    { feature: 'Core Flow', percent: results.length ? Math.round((passed / results.length) * 100) : 0 },
    { feature: 'Edge Cases', percent: results.length ? Math.max(0, Math.round(((passed - failed) / results.length) * 100)) : 0 },
  ];

  return (
    <section className="panel p-4">
      <h2 className="mb-3 text-lg font-semibold">Test Results</h2>
      <div className="mb-3 grid gap-3 md:grid-cols-4">
        <div className="rounded bg-slate-900/50 p-3 text-sm">Passed: <span className="text-emerald-300">{passed}</span></div>
        <div className="rounded bg-slate-900/50 p-3 text-sm">Failed: <span className="text-rose-300">{failed}</span></div>
        <div className="rounded bg-slate-900/50 p-3 text-sm">Skipped: <span className="text-amber-300">{skipped}</span></div>
        <div className="rounded bg-slate-900/50 p-3 text-sm">Duration: {(totalDuration / 1000).toFixed(2)}s</div>
      </div>
      <div className="grid gap-3 md:grid-cols-2">
        <div className="h-48 rounded bg-slate-950 p-2">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={donutData} dataKey="value" nameKey="name" innerRadius={45} outerRadius={70}>
                {donutData.map((entry) => (
                  <Cell key={entry.name} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="h-48 rounded bg-slate-950 p-2">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={coverage}>
              <XAxis dataKey="feature" stroke="#9cb0d5" />
              <YAxis stroke="#9cb0d5" />
              <Tooltip />
              <Bar dataKey="percent" fill="#00b4d8" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="mt-3 space-y-2 text-xs">
        {results.map((result) => (
          <div key={`${result.testName}-${result.durationMs}`} className="rounded border border-slate-700 bg-slate-900/40 p-2">
            <div className="flex items-center justify-between">
              <span>{result.testStatus.toUpperCase()} - {result.testName}</span>
              <span>{result.durationMs}ms</span>
            </div>
            {result.errorMessage && <div className="mt-1 text-rose-300">{result.errorMessage}</div>}
          </div>
        ))}
      </div>
    </section>
  );
}
