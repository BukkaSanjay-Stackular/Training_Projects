import { SAMPLE_SOWS } from '../store/pipeline.store';

interface SOWInputProps {
  value: string;
  onChange: (value: string) => void;
}

export function SOWInput({ value, onChange }: SOWInputProps): JSX.Element {
  const lines = value.split('\n').length;
  const chars = value.length;

  return (
    <section className="panel p-4">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">Statement of Work</h2>
        <div className="flex items-center gap-2">
          <label htmlFor="sow-examples" className="text-xs text-slate-300">Load example</label>
          <select
            id="sow-examples"
            className="rounded border border-slate-700 bg-slate-900 px-2 py-1 text-xs"
            onChange={(e) => {
              const item = SAMPLE_SOWS.find((sample) => sample.label === e.target.value);
              if (item) {
                onChange(item.text);
              }
            }}
            defaultValue=""
          >
            <option value="" disabled>Select</option>
            {SAMPLE_SOWS.map((sample) => (
              <option key={sample.label} value={sample.label}>{sample.label}</option>
            ))}
          </select>
        </div>
      </div>
      <textarea
        data-testid="sow-input"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="mono min-h-[220px] w-full rounded-lg border border-slate-700 bg-slate-950 p-3 text-sm text-slate-100 outline-none focus:border-cyan-400"
      />
      <div className="mt-2 text-xs text-slate-400">{chars} chars | {lines} lines</div>
    </section>
  );
}
