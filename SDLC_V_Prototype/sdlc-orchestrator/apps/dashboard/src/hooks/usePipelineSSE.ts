import { useEffect, useState } from 'react';
import { PipelineEvent, usePipelineStore } from '../store/pipeline.store';

export function usePipelineSSE(runId: string | null): { connected: boolean } {
  const handleSSEEvent = usePipelineStore((state) => state.handleSSEEvent);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    if (!runId) {
      return;
    }

    const source = new EventSource(`/api/pipeline/stream/${runId}`);

    source.onopen = () => {
      setConnected(true);
    };

    source.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data) as PipelineEvent;
        handleSSEEvent(payload);
      } catch {
        // ignore malformed event
      }
    };

    source.onerror = () => {
      setConnected(false);
    };

    return () => {
      source.close();
      setConnected(false);
    };
  }, [runId, handleSSEEvent]);

  return { connected };
}
