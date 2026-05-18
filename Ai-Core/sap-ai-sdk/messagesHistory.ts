import 'dotenv/config';
import { OrchestrationClient } from '@sap-ai-sdk/orchestration';

const orchestrationClient = new OrchestrationClient({
    // define the language model to be used
    promptTemplating: {
        model: {
            name: 'gpt-4o',
            params: { temperature: 0.2, max_tokens: 500 }
        }
    }
});

const response = await orchestrationClient.chatCompletion({
    messages: [
        {
            role: 'user',
            content: 'What is My name'
        },
        {
            role: 'system',
            content: 'You are a helpful assistant who remembers all details that user shares with you.'
        },
        {
            role: 'user',
            content: 'My name is John Doe.'
        },
        {
            role: 'assistant',
            content: "Hi John Doe, nice to meet you! I'm an AI assistant. I'll remember that your name is John Doe as we continue our conversation."
        }
    ]
})

console.log(response.getContent());
