import 'dotenv/config';
import { OrchestrationClient, buildTranslationConfig } from '@sap-ai-sdk/orchestration';


const inputTranslation = buildTranslationConfig('input', {
  sourceLanguage: 'en-US',
  targetLanguage: 'de-DE'
});

const outputTranslation = buildTranslationConfig('output', {
  sourceLanguage: 'en-US',
  targetLanguage: 'de-DE'
});

const orchestrationClient = new OrchestrationClient({
  promptTemplating: {
    model: {
      name: 'gpt-4o'
    }
  },
  translation: {
    input: inputTranslation,
    output: outputTranslation
  }
});

const response = await orchestrationClient.chatCompletion({
  messages: [
    {
      role: 'user',
      content: 'Write an abstract for a thriller playing at SAP headquarters.'
    }
  ]
});

console.log('Response:', response.getContent());