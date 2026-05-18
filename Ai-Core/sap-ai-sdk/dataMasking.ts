import 'dotenv/config';
import { OrchestrationClient } from '@sap-ai-sdk/orchestration';
import { buildDpiMaskingProvider } from '@sap-ai-sdk/orchestration';

const maskingProvider = buildDpiMaskingProvider({
  method : 'anonymization',
  entities: [
    'profile-person',
    {
        type : 'profile-email',
        replacement_strategy: {
            method: 'fabricated_data'
        }
    },
    {
        type: 'custom',
        regex: '\\b[0-9]{4}\\d{3}-\\d{2}-\\d{4}\\b', // Example regex for SSN format
        replacement_strategy: {
            method: 'constant',
            value: 'REDACTED_ID'
        }
    }
  ]
});

const orchestrationClient = new OrchestrationClient({
  promptTemplating: {
    model: {
        name: 'gpt-4o',
        params: { temperature: 0.2, max_tokens: 500 }
    }
  },
  masking: {
    masking_providers : [maskingProvider]
  }
});


const response = await orchestrationClient.chatCompletion({
    messages: [
        {
            role: 'user',
            content: 'Please write an email to user {{?User}} ({{?email}}) about the amazing capabilities of SAP AI Core!'
        }
    ],
    placeholderValues: {
        User: 'John Doe',
        email: 'john.doe@example.com'
    }
})

console.log('Response:', response.getContent());