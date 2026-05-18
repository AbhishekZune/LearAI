import 'dotenv/config';
import { OrchestrationClient } from '@sap-ai-sdk/orchestration';
import type { ChatCompletionTool, ToolChatMessage } from '@sap-ai-sdk/orchestration';

const convertTempTool: ChatCompletionTool = {
  type: 'function',
  function: {
    name: 'convert_temperature_to_fahrenheit',
    description: 'Converts temperature from Celsius to Fahrenheit',
    parameters: {
      type: 'object',
      properties: {
        temperature: {
          type: 'number',
          description: 'The temperature value in Celsius to convert.'
        }
      },
      required: ['temperature']
    }
  }
};

const templatedClient = new OrchestrationClient({
  promptTemplating: {
    model: {
      name: 'gpt-4o',
      params: { temperature: 0.1, max_tokens: 500 }
    },
    prompt: {
      template: [
        { role: 'system', content: 'You are a helpful assistant' },
        { role: 'user', content: 'What is capital of {{?Country}}?' }
      ]
    }
  }
});

const response = await templatedClient.chatCompletion({
  placeholderValues: { Country: 'India' }
});


console.log('\n');
console.log(response.getContent());

// console.log(response.getFinishReason());
// console.log(response.getAllMessages());
// console.log(response.getAssistantMessage());
console.log("\n");
console.log(JSON.stringify(response.getTokenUsage()));


const orchestrationClient = new OrchestrationClient({
  // define the language model to be used
  promptTemplating: {
    prompt: {
      tools: [convertTempTool]
    },
    model: {
      name: 'gpt-4o'
    }
  }
});

const response1 = await orchestrationClient.chatCompletion({
  messages: [
    {
      role: 'system',
      content: 'You are a helpful AI that converts temperatures.'
    },
    { role: 'user', content: 'What is 100 degree Celsius in Fahrenheit?' }
  ]
});


console.log(response1.getContent());
console.log(JSON.stringify(response1.getAllMessages(), null, 2));

console.log("\n");
const messages = response1.getAllMessages();
// const lastMessage = messages[messages.length - 1];
const initialResponse = response1.getAssistantMessage();

if (initialResponse && initialResponse.role == 'assistant' && initialResponse.tool_calls?.length) {
  const toolCall = initialResponse.tool_calls[0];
  const args = JSON.parse(toolCall.function.arguments);

  const fahrenheit = (args.temperature * 9) / 5 + 32;

  const finalResponse = await orchestrationClient.chatCompletion({
    messages: [
      ...messages,
      {
        role: 'tool',
        tool_call_id: toolCall.id,
        content: JSON.stringify({ fahrenheit })
      }
    ]
  });

  console.log(finalResponse.getContent());
}




