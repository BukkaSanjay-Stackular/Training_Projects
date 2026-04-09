import { useMemo, useState } from 'react';
import { Copy } from 'lucide-react';
import { UIScreen } from '../store/pipeline.store';

interface UIDesignViewerProps {
  runId: string | null;
  screens: UIScreen[];
}

export function UIDesignViewer({ runId, screens }: UIDesignViewerProps): JSX.Element {
  const [active, setActive] = useState(0);
  const [device, setDevice] = useState<'desktop' | 'tablet' | 'mobile'>('desktop');

  const width = useMemo(() => {
    if (device === 'tablet') return 820;
    if (device === 'mobile') return 390;
    return 1200;
  }, [device]);

  const activeScreen = screens[active];
  const iframeSrc = runId && activeScreen ? `/api/artifacts/${runId}/ui-screens/${activeScreen.id}` : 'about:blank';

  return (
    <section className="panel p-4">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold">UI Design Viewer</h2>
        <div className="flex items-center gap-2 text-xs">
          {(['desktop', 'tablet', 'mobile'] as const).map((mode) => (
            <button
              key={mode}
              className={`rounded px-2 py-1 ${device === mode ? 'bg-cyan-500 text-black' : 'bg-slate-800 text-slate-200'}`}
              onClick={() => setDevice(mode)}
            >
              {mode}
            </button>
          ))}
          {activeScreen?.preview && (
            <button
              className="inline-flex items-center gap-1 rounded bg-slate-800 px-2 py-1"
              onClick={() => navigator.clipboard.writeText(activeScreen.preview ?? '')}
            >
              <Copy size={12} /> View Source
            </button>
          )}
        </div>
      </div>
      <div className="mb-3 flex flex-wrap gap-2">
        {screens.map((screen, idx) => (
          <button
            key={screen.id}
            className={`rounded border px-3 py-1 text-xs ${active === idx ? 'border-cyan-300 text-cyan-200' : 'border-slate-700 text-slate-300'}`}
            onClick={() => setActive(idx)}
          >
            {screen.name}
          </button>
        ))}
      </div>
      <div className="overflow-auto rounded-lg border border-slate-700 bg-slate-950 p-3">
        <iframe title="ui-design" src={iframeSrc} style={{ width, minHeight: 520, border: '0' }} sandbox="allow-same-origin" />
      </div>
    </section>
  );
}
