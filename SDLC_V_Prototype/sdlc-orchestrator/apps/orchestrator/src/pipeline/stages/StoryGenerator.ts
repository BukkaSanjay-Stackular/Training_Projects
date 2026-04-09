import { v4 as uuidv4 } from 'uuid';
import { AppDatabase } from '../../db/Database.js';
import { AzureDevOpsClient } from '../../integrations/AzureDevOps.js';
import { ClaudeClient } from '../../integrations/ClaudeClient.js';
import { PipelineContext, UserStory } from '../PipelineEvent.js';
import { withRetry } from './retry.js';

interface StoryResponse {
  stories: UserStory[];
}

const STORY_PROMPT = `System: You are an agile product manager. Generate granular user stories from this feature list.
For each feature, produce 2-4 user stories in this exact JSON format:
{
  "stories": [
    {
      "id": "US-001",
      "title": "string",
      "userRole": "string",
      "goal": "string",
      "benefit": "string",
      "acceptanceCriteria": ["criterion 1", "criterion 2", "criterion 3"],
      "storyPoints": 1|2|3|5|8,
      "priority": "Critical"|"High"|"Medium"|"Low",
      "tags": ["string"],
      "sprint": 1|2|3
    }
  ]
}
Output ONLY valid JSON.`;

export class StoryGenerator {
  constructor(
    private readonly claude: ClaudeClient,
    private readonly devops: AzureDevOpsClient,
    private readonly db: AppDatabase,
  ) {}

  async run(
    context: PipelineContext,
    options: {
      emit: (message: string, level?: 'info' | 'success' | 'warning' | 'error', data?: Record<string, unknown>) => void;
      signal?: AbortSignal;
    },
  ): Promise<UserStory[]> {
    if (!context.sowAnalysis) {
      throw new Error('SOW analysis required before story generation');
    }

    options.emit('stories:generating');

    const generated = await withRetry(async () => {
      try {
        return await this.claude.generateJSON<StoryResponse>({
          system: STORY_PROMPT,
          user: JSON.stringify({ features: context.sowAnalysis?.features }),
          signal: options.signal,
        });
      } catch {
        return this.claude.generateJSON<StoryResponse>({
          system: STORY_PROMPT,
          user: `The previous response was not valid JSON. Return ONLY the JSON, nothing else. ${JSON.stringify({ features: context.sowAnalysis?.features })}`,
          signal: options.signal,
        });
      }
    });

    const stories = generated.stories;
    options.emit('stories:generated', 'success', { total: stories.length });

    for (const story of stories) {
      options.emit(`devops:pushing:${story.id}`, 'info', { artifactId: story.id });
      try {
        const workItem = await withRetry(() => this.devops.createWorkItem(story));
        story.azureWorkItemId = workItem.id;
        story.azureWorkItemUrl = workItem.url;
        options.emit(`devops:pushed:${story.id}`, 'success', {
          artifactId: story.id,
          workItemId: workItem.id,
          workItemUrl: workItem.url,
        });
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown DevOps error';
        options.emit(`devops:failed:${story.id}`, 'warning', { errorMessage, artifactId: story.id });
      }

      this.db.addArtifact({
        id: uuidv4(),
        runId: context.runId,
        type: 'story',
        preview: story.title,
        metadata: story as unknown as Record<string, unknown>,
        azureWorkItemId: story.azureWorkItemId,
        azureWorkItemUrl: story.azureWorkItemUrl,
      });
    }

    options.emit('devops:complete', 'success', { total: stories.length });
    return stories;
  }
}
