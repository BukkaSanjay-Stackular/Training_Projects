import { z } from 'zod';

export const StageSchema = z.enum(['sow', 'design', 'stories', 'code', 'tests', 'complete']);
export const EventTypeSchema = z.enum(['log', 'progress', 'artifact', 'error', 'stage_change']);
export const EventLevelSchema = z.enum(['info', 'success', 'warning', 'error']);

export type StageName = z.infer<typeof StageSchema>;
export type EventType = z.infer<typeof EventTypeSchema>;
export type EventLevel = z.infer<typeof EventLevelSchema>;

export interface PipelineEvent {
  id: string;
  runId: string;
  timestamp: string;
  stage: StageName;
  type: EventType;
  level: EventLevel;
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

export interface SowFeature {
  id: string;
  title: string;
  description: string;
  priority: 'P0' | 'P1' | 'P2';
  complexity: 'low' | 'medium' | 'high';
}

export interface SowActor {
  role: string;
  description: string;
}

export interface SowAnalysis {
  projectName: string;
  clientName: string;
  summary: string;
  features: SowFeature[];
  actors: SowActor[];
  technicalRequirements: string[];
  apiRequired: boolean;
  estimatedSprints: number;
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

export interface GeneratedFileManifest {
  files: Array<{
    path: string;
    description: string;
    dependencies: string[];
    prompt: string;
  }>;
}

export interface TestResult {
  testName: string;
  testStatus: 'pass' | 'fail' | 'skip';
  durationMs: number;
  errorMessage?: string;
  file?: string;
}

export interface PipelineContext {
  runId: string;
  sowText: string;
  projectSlug: string;
  sowAnalysis?: SowAnalysis;
  uiScreens?: string[];
  stories?: UserStory[];
  generatedCodeRoot?: string;
  testResults?: TestResult[];
}
