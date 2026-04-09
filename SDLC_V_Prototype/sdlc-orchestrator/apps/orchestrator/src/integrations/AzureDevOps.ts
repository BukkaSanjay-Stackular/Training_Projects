import { UserStory } from '../pipeline/PipelineEvent.js';

export class AzureDevOpsClient {
  private baseUrl: string;
  private headers: Record<string, string>;

  constructor() {
    const pat = Buffer.from(`:${process.env.AZURE_DEVOPS_PAT ?? ''}`).toString('base64');
    this.baseUrl = `https://dev.azure.com/${process.env.AZURE_DEVOPS_ORG}/${process.env.AZURE_DEVOPS_PROJECT}`;
    this.headers = {
      Authorization: `Basic ${pat}`,
      'Content-Type': 'application/json-patch+json',
    };
  }

  async createWorkItem(story: UserStory): Promise<{ id: number; url: string }> {
    const project = process.env.AZURE_DEVOPS_PROJECT ?? '';
    const body = [
      { op: 'add', path: '/fields/System.Title', value: story.title },
      { op: 'add', path: '/fields/System.Description', value: this.formatDescription(story) },
      { op: 'add', path: '/fields/Microsoft.VSTS.Common.Priority', value: this.mapPriority(story.priority) },
      { op: 'add', path: '/fields/Microsoft.VSTS.Scheduling.StoryPoints', value: story.storyPoints },
      { op: 'add', path: '/fields/System.Tags', value: story.tags.join('; ') },
      { op: 'add', path: '/fields/System.IterationPath', value: `${project}\\Sprint ${story.sprint}` },
      { op: 'add', path: '/fields/System.WorkItemType', value: 'User Story' },
    ];

    const res = await fetch(`${this.baseUrl}/_apis/wit/workitems/$User%20Story?api-version=7.1`, {
      method: 'POST',
      headers: this.headers,
      body: JSON.stringify(body),
    });

    if (!res.ok) {
      throw new Error(`DevOps API error: ${res.status} ${await res.text()}`);
    }

    const data = (await res.json()) as { id: number; _links: { html: { href: string } } };
    return {
      id: data.id,
      url: data._links.html.href,
    };
  }

  private formatDescription(story: UserStory): string {
    return `<div><p><strong>As a</strong> ${story.userRole}, <strong>I want to</strong> ${story.goal}, <strong>so that</strong> ${story.benefit}.</p><h4>Acceptance Criteria</h4><ul>${story.acceptanceCriteria.map((c) => `<li>${c}</li>`).join('')}</ul></div>`;
  }

  private mapPriority(priority: UserStory['priority']): number {
    return { Critical: 1, High: 2, Medium: 3, Low: 4 }[priority] ?? 3;
  }
}
