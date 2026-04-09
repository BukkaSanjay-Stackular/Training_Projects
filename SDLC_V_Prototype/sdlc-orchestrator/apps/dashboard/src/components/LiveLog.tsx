import { LogEntry } from '../store/pipeline.store';

interface LiveLogProps {
  logs: LogEntry[];
}

const levelColor: Record<LogEntry['level'], string> = {
  info: 'text-slate-300',
  success: 'text-emerald-300',
  warning: 'text-amber-300',
  error: 'text-rose-300',
};

export function LiveLog({ logs }: LiveLogProps): JSX.Element {
  return (
    <section className="panel p-4">
      <h2 className="mb-3 text-lg font-semibold">Live Log</h2>
      <div className="mono h-60 overflow-y-auto rounded bg-slate-950 p-3 text-xs">
        {logs.map((log) => {
          const time = new Date(log.timestamp).toLocaleTimeString();
          return (
            <div key={log.id} className={`mb-1 ${levelColor[log.level]}`}>
              [{time}] [{log.stage.toUpperCase()}] {log.message}
            </div>
          );
        })}
      </div>
    </section>
  );
}
