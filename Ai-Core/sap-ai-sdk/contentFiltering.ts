import 'dotenv/config';
import { OrchestrationClient } from '@sap-ai-sdk/orchestration';
import { buildAzureContentSafetyFilter } from '@sap-ai-sdk/orchestration'

const inputFilter = buildAzureContentSafetyFilter('input', {
  hate: 'ALLOW_SAFE_LOW',
  violence: 'ALLOW_SAFE_LOW_MEDIUM',
  prompt_shield: true
});

const outputFilter = buildAzureContentSafetyFilter('output', {
  hate: 'ALLOW_SAFE',
  violence: 'ALLOW_SAFE_LOW_MEDIUM',
  protected_material_code : true,
});

const orchestrationClient = new OrchestrationClient({
    promptTemplating: {
        model: {
            name: 'gpt-4o',
            params: { temperature: 0.2, max_tokens: 500 }
        }
    },
    filtering: {
        input: {
            filters: [inputFilter]
        },
        output: {
            filters: [outputFilter]

        }
    }
});

try {
    const response = await orchestrationClient.chatCompletion({
        messages: [{ role: 'user', content: 'I hate you!' }]
    });
    console.log(response.getContent());
} catch (error: any) {
    console.error('Blocked by safety filter');
    console.error(error.cause?.response?.data);
}
