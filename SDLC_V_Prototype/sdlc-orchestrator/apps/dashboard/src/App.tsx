import { useMemo } from 'react';
import { CodeViewer } from './components/CodeViewer';
import { DevOpsPanel } from './components/DevOpsPanel';
import { LiveLog } from './components/LiveLog';
import { PipelineHeader } from './components/PipelineHeader';
import { SOWInput } from './components/SOWInput';
import { StageTimeline } from './components/StageTimeline';
import { TestResultsPanel } from './components/TestResultsPanel';
import { UIDesignViewer } from './components/UIDesignViewer';
import { UserStoryBoard } from './components/UserStoryBoard';
import { usePipelineSSE } from './hooks/usePipelineSSE';
import { usePipelineStore } from './store/pipeline.store';

export default function App(): JSX.Element {
  const {
    currentRunId,
    isRunning,
    sow,
    stages,
    userStories,
    uiScreens,
    codeFiles,
    testResults,
    devopsItems,
    logs,
    startedAt,
    setSow,
    startPipeline,
    cancelPipeline,
  } = usePipelineStore();

  const { connected } = usePipelineSSE(currentRunId);

  const projectName = useMemo(() => {
    const match = sow.match(/Project:\s*(.+)/i);
    return match?.[1] ?? 'Untitled Project';
  }, [sow]);

  return (
    <div className="mx-auto flex max-w-[1600px] flex-col gap-4 p-4">
      <PipelineHeader
        projectName={projectName}
        runId={currentRunId}
        isRunning={isRunning}
        connected={connected}
        startedAt={startedAt}
        onRun={() => void startPipeline()}
        onCancel={() => void cancelPipeline()}
      />

      <StageTimeline stages={stages} />

      <div className="grid gap-4 lg:grid-cols-[1fr_340px]">
        <div className="space-y-4">
          <SOWInput value={sow} onChange={setSow} />
          <LiveLog logs={logs} />
          <UserStoryBoard stories={userStories} />
          <UIDesignViewer runId={currentRunId} screens={uiScreens} />
          <CodeViewer runId={currentRunId} files={codeFiles} />
          <TestResultsPanel results={testResults} />
        </div>
        <DevOpsPanel
          org={import.meta.env.VITE_AZURE_DEVOPS_ORG ?? 'your-org-name'}
          project={import.meta.env.VITE_AZURE_DEVOPS_PROJECT ?? 'your-project-name'}
          items={devopsItems}
        />
      </div>
    </div>
  );
}
