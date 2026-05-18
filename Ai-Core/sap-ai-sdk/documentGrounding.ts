import 'dotenv/config';
import { buildDocumentGroundingConfig, OrchestrationClient } from '@sap-ai-sdk/orchestration';


//orchestration client without any special features
const orchestrationClient = new OrchestrationClient({
    promptTemplating: {
        model: {
            name: 'gpt-4o',
            params: { temperature: 0.2, max_tokens: 500 }
        }

    },
    grounding: buildDocumentGroundingConfig({
        placeholders: {
            input: ['groundingRequest'],
            output: 'groundingOutput'
        },
        // metadata_params: ['PARAM_NAME']
        filters: [
            {
                id: 'FILTER_ID',
                // data_repository_type: 'vector', // optional, default to 'vector'
                data_repositories: ['REPOSITORY_ID']
            }
        ]
    })
},
    {
        resourceGroup: 'myresoursegroup'
    });

const response = await orchestrationClient.chatCompletion({
    messages: [
        {
            role: 'user',
            content:
                'UserQuestion: {{?groundingRequest}} Context: {{?groundingOutput}}'
        }
    ],
    placeholderValues: {
        groundingRequest: 'Give me a short introduction of SAP AI Core.'
    }
});