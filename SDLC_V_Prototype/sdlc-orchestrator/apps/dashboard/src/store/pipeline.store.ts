import { create } from 'zustand';

export type StageKey = 'sow' | 'design' | 'stories' | 'code' | 'tests';

export interface PipelineEvent {
  id: string;
  runId: string;
  timestamp: string;
  stage: StageKey | 'complete';
  type: 'log' | 'progress' | 'artifact' | 'error' | 'stage_change';
  level: 'info' | 'success' | 'warning' | 'error';
  message: string;
  data?: {
    artifactType?: 'story' | 'ui_screen' | 'code_file' | 'test_file';
    artifactId?: string;
    artifactPath?: string;
    preview?: string;
    percent?: number;
    current?: number;
    total?: number;
    workItemId?: number;
    workItemUrl?: string;
    testName?: string;
    testStatus?: 'pass' | 'fail' | 'skip';
    durationMs?: number;
    errorMessage?: string;
  };
}

export interface StageState {
  status: 'pending' | 'running' | 'done' | 'error';
  percent: number;
}

export interface UserStory {
  id: string;
  title: string;
  userRole: string;
  goal: string;
  benefit: string;
  acceptanceCriteria: string[];
  storyPoints: 1 | 2 | 3 | 5 | 8;
  priority: 'Critical' | 'High' | 'Medium' | 'Low';
  tags: string[];
  sprint: 1 | 2 | 3;
  azureWorkItemId?: number;
  azureWorkItemUrl?: string;
}

export interface UIScreen {
  id: string;
  name: string;
  path: string;
  preview?: string;
}

export interface CodeFile {
  path: string;
  preview: string;
  status: 'pending' | 'generating' | 'done';
  content?: string;
}

export interface TestResult {
  testName: string;
  testStatus: 'pass' | 'fail' | 'skip';
  durationMs: number;
  errorMessage?: string;
}

export interface DevOpsItem {
  storyId: string;
  workItemId: number;
  workItemUrl: string;
  title: string;
  sprint: 1 | 2 | 3;
  status: 'pushed' | 'failed';
}

export interface LogEntry {
  id: string;
  timestamp: string;
  stage: string;
  message: string;
  level: 'info' | 'success' | 'warning' | 'error';
}

interface PipelineStore {
  currentRunId: string | null;
  isRunning: boolean;
  sow: string;
  stages: Record<StageKey, StageState>;
  userStories: UserStory[];
  uiScreens: UIScreen[];
  codeFiles: CodeFile[];
  testResults: TestResult[];
  devopsItems: DevOpsItem[];
  logs: LogEntry[];
  startedAt: number | null;
  setSow: (text: string) => void;
  startPipeline: () => Promise<void>;
  cancelPipeline: () => Promise<void>;
  handleSSEEvent: (event: PipelineEvent) => void;
  clearRun: () => void;
}

const baseStages: Record<StageKey, StageState> = {
  sow: { status: 'pending', percent: 0 },
  design: { status: 'pending', percent: 0 },
  stories: { status: 'pending', percent: 0 },
  code: { status: 'pending', percent: 0 },
  tests: { status: 'pending', percent: 0 },
};

export const SAMPLE_SOWS = [
  {
    label: 'Task Manager',
    text: `Project: TeamFlow - Task Management Platform\nClient: Acme Corp\n\nBuild a web-based task management application for distributed teams.\nFeatures: user auth (JWT), task CRUD with priorities/due dates,\nteam member assignment, kanban board, email notifications, REST API.\nTech: React, Node.js, PostgreSQL. Target: 50 concurrent users.`,
  },
  {
    label: 'E-Commerce',
    text: `Project: ShopEase - B2C E-Commerce Platform\nClient: RetailCo\n\nBuild a modern e-commerce platform for selling physical products online.\nFeatures: product catalog with search/filter, shopping cart, Stripe checkout,\norder tracking, admin dashboard, inventory management, email receipts.\nTech: Next.js, Node.js, MongoDB. Target: 500 daily active users.`,
  },
  {
    label: 'Analytics Dashboard',
    text: `Project: DataPulse - Analytics SaaS\nClient: AnalyticsCo\n\nBuild a multi-tenant analytics dashboard for business intelligence.\nFeatures: data upload (CSV/Excel), interactive charts, custom reports,\nuser management, API integrations (Google Analytics, Salesforce), exports.\nTech: React, Python FastAPI, ClickHouse. Target: 200 organizations.`,
  },
];

export const usePipelineStore = create<PipelineStore>((set, get) => ({
  currentRunId: null,
  isRunning: false,
  sow: SAMPLE_SOWS[0].text,
  stages: baseStages,
  userStories: [],
  uiScreens: [],
  codeFiles: [],
  testResults: [],
  devopsItems: [],
  logs: [],
  startedAt: null,
  setSow: (text) => set({ sow: text }),
  startPipeline: async () => {
    const sow = get().sow.trim();
    if (!sow || get().isRunning) {
      return;
    }

    set({
      isRunning: true,
      userStories: [],
      uiScreens: [],
      codeFiles: [],
      testResults: [],
      devopsItems: [],
      logs: [],
      startedAt: Date.now(),
      stages: {
        sow: { status: 'pending', percent: 0 },
        design: { status: 'pending', percent: 0 },
        stories: { status: 'pending', percent: 0 },
        code: { status: 'pending', percent: 0 },
        tests: { status: 'pending', percent: 0 },
      },
    });

    const res = await fetch('/api/pipeline/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sow }),
    });

    if (!res.ok) {
      const text = await res.text();
      set({
        isRunning: false,
        logs: [
          {
            id: crypto.randomUUID(),
            timestamp: new Date().toISOString(),
            stage: 'system',
            level: 'error',
            message: `Failed to start pipeline: ${text}`,
          },
        ],
      });
      return;
    }

    const payload = (await res.json()) as { runId: string };
    set({ currentRunId: payload.runId });
  },
  cancelPipeline: async () => {
    const runId = get().currentRunId;
    if (!runId) {
      return;
    }
    await fetch(`/api/pipeline/run/${runId}`, { method: 'DELETE' });
    set({ isRunning: false });
  },
  handleSSEEvent: (event) => {
    set((state) => {
      const logs = [
        ...state.logs,
        {
          id: event.id,
          timestamp: event.timestamp,
          stage: event.stage,
          message: event.message,
          level: event.level,
        },
      ].slice(-500);

      const nextStages = { ...state.stages };
      if (event.type === 'stage_change' && event.stage !== 'complete') {
        for (const key of Object.keys(nextStages) as StageKey[]) {
          if (key === event.stage) {
            nextStages[key] = { ...nextStages[key], status: 'running' };
          } else if (nextStages[key].status === 'running') {
            nextStages[key] = { ...nextStages[key], status: 'done', percent: 100 };
          }
        }
      }

      if (event.stage !== 'complete' && event.data?.percent !== undefined) {
        const existing = nextStages[event.stage];
        if (existing) {
          nextStages[event.stage] = { ...existing, percent: event.data.percent };
          if (event.data.percent >= 100) {
            nextStages[event.stage].status = 'done';
          }
        }
      }

      const codeFiles = [...state.codeFiles];
      if (event.message.startsWith('code:generating:')) {
        const path = event.message.replace('code:generating:', '');
        if (!codeFiles.find((f) => f.path === path)) {
          codeFiles.push({ path, preview: '', status: 'generating' });
        }
      }
      if (event.message.startsWith('code:file:written:')) {
        const path = event.message.replace('code:file:written:', '');
        const existing = codeFiles.find((f) => f.path === path);
        if (existing) {
          existing.status = 'done';
          existing.preview = event.data?.preview ?? existing.preview;
        }
      }

      let uiScreens = [...state.uiScreens];
      if (event.message === 'ui:screen:complete' && event.data?.artifactPath) {
        const name = event.data.artifactPath.split('/').pop() ?? event.data.artifactPath;
        uiScreens = [
          ...uiScreens,
          {
            id: event.id,
            name,
            path: event.data.artifactPath,
            preview: event.data.preview,
          },
        ];
      }

      const userStories = [...state.userStories];
      const devopsItems = [...state.devopsItems];
      if (event.message.startsWith('devops:pushed:')) {
        const storyId = event.message.replace('devops:pushed:', '');
        const story = userStories.find((item) => item.id === storyId);
        if (story && event.data?.workItemId && event.data.workItemUrl) {
          story.azureWorkItemId = event.data.workItemId;
          story.azureWorkItemUrl = event.data.workItemUrl;
          devopsItems.push({
            storyId,
            workItemId: event.data.workItemId,
            workItemUrl: event.data.workItemUrl,
            title: story.title,
            sprint: story.sprint,
            status: 'pushed',
          });
        }
      }

      if (event.message === 'stories:generated') {
        void fetch(`/api/artifacts/${event.runId}/stories`)
          .then((res) => res.json())
          .then((data: { stories: Array<{ metadata: string }> }) => {
            const parsedStories = data.stories.map((row) => JSON.parse(row.metadata) as UserStory);
            set({ userStories: parsedStories });
          });
      }

      const testResults = [...state.testResults];
      if (event.message.startsWith('test:result:') && event.data?.testName && event.data?.testStatus && event.data.durationMs !== undefined) {
        testResults.push({
          testName: event.data.testName,
          testStatus: event.data.testStatus,
          durationMs: event.data.durationMs,
          errorMessage: event.data.errorMessage,
        });
      }

      const finished = event.stage === 'complete';
      return {
        logs,
        stages: nextStages,
        codeFiles,
        uiScreens,
        userStories,
        devopsItems,
        testResults,
        isRunning: finished ? false : state.isRunning,
      };
    });
  },
  clearRun: () =>
    set({
      currentRunId: null,
      isRunning: false,
      userStories: [],
      uiScreens: [],
      codeFiles: [],
      testResults: [],
      devopsItems: [],
      logs: [],
      startedAt: null,
      stages: {
        sow: { status: 'pending', percent: 0 },
        design: { status: 'pending', percent: 0 },
        stories: { status: 'pending', percent: 0 },
        code: { status: 'pending', percent: 0 },
        tests: { status: 'pending', percent: 0 },
      },
    }),
}));
