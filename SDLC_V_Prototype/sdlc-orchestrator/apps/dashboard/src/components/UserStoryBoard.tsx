import { useState } from 'react';
import { UserStory } from '../store/pipeline.store';

interface UserStoryBoardProps {
  stories: UserStory[];
}

const priorityStyle: Record<UserStory['priority'], string> = {
  Critical: 'bg-rose-500/20 text-rose-200 border-rose-500/40',
  High: 'bg-orange-500/20 text-orange-200 border-orange-500/40',
  Medium: 'bg-amber-500/20 text-amber-200 border-amber-500/40',
  Low: 'bg-sky-500/20 text-sky-200 border-sky-500/40',
};

export function UserStoryBoard({ stories }: UserStoryBoardProps): JSX.Element {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  return (
    <section className="panel p-4">
      <h2 className="mb-3 text-lg font-semibold">User Story Board</h2>
      <div className="grid gap-3 md:grid-cols-3">
        {[1, 2, 3].map((sprint) => (
          <div key={sprint} className="rounded-lg border border-slate-700 bg-slate-900/40 p-3">
            <h3 className="mb-2 text-sm font-semibold text-cyan-300">Sprint {sprint}</h3>
            <div className="space-y-2">
              {stories.filter((story) => story.sprint === sprint).map((story) => (
                <button
                  key={story.id}
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 p-2 text-left"
                  onClick={() => setExpandedId((current) => (current === story.id ? null : story.id))}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="mono text-xs text-slate-300">{story.id}</p>
                      <p className="text-sm font-medium">{story.title}</p>
                    </div>
                    <span className={`rounded border px-2 py-0.5 text-xs ${priorityStyle[story.priority]}`}>{story.priority}</span>
                  </div>
                  <div className="mt-1 text-xs text-slate-400">{story.storyPoints} pts • {story.acceptanceCriteria.length} criteria</div>
                  {story.azureWorkItemUrl && (
                    <a href={story.azureWorkItemUrl} target="_blank" rel="noreferrer" className="mt-1 inline-block text-xs text-cyan-300 underline">
                      PUSHED #{story.azureWorkItemId}
                    </a>
                  )}
                  {expandedId === story.id && (
                    <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-200">
                      {story.acceptanceCriteria.map((criterion) => (
                        <li key={criterion}>{criterion}</li>
                      ))}
                    </ul>
                  )}
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
