import 'dotenv/config';
import { OrchestrationClient } from '@sap-ai-sdk/orchestration';

export const orchestrationClient = new OrchestrationClient({
  promptTemplating: {
    model: {
      name: 'gpt-4o',
      params: {
        temperature: 0.2,
        max_tokens: 500
      }
    }
  }
});
