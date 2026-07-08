from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from openai.types.responses.response_input_param import FunctionCallOutput, ResponseInputParam
from azure.ai.projects.models import FunctionTool
from azure.identity import DefaultAzureCredential
from src.functions import search_policies
import json
from src.config import project_endpoint, model_deployment

class HRPolicyAssistant:

    def __init__(self):
          self.search_tool = FunctionTool(
                name="search_policies",
                description="Search the company's HR policies.",
                parameters={
                    "type":"object",
                    "properties":{
                        "policy":{
                            "type":"string",
                            "description":"the policy which the user asks for (e.g 'casual leave', 'scik leave', 'notice period')"}
                    },
                    "required":["policy"],
                    "additionalProperties":False
                },
                strict=True
            )
          
          self.credentials = DefaultAzureCredential()
          self.project_client = AIProjectClient(
               endpoint=project_endpoint,
               credential=self.credentials
          )
          self.openai_client = self.project_client.get_openai_client()
          self.agent = self.project_client.agents.create_version(
                agent_name="policy-search-agent",
                definition=PromptAgentDefinition(
                model=model_deployment,
                instructions="""you are HR assistant who helps the users find information about the
                    company policies Use the available tools to assist users with their inquiries.""",
                tools=[self.search_tool],
                ),
            )
          self.conversation = self.openai_client.conversations.create()
          self.input_list: ResponseInputParam = []
            
          

    def get_response(self,user_input):
            print("=" * 50)
            print("get_response() called")
            print(f"User input: {user_input}")
            # while True:
            #     user_input = input("Enter a prompt for the agent. Use 'quit' to exit.\nUSER: ").strip()
            #     if user_input.lower() == "quit":
            #         print("Exiting chat.")
            #         break

            self.openai_client.conversations.items.create(
                conversation_id=self.conversation.id,
                items=[{"type": "message", "role": "user", "content": user_input}],
            )

            response = self.openai_client.responses.create(
                conversation=self.conversation.id,
                extra_body={
                    "agent_reference":{"name":self.agent.name,
                                    "type":"agent_reference"}
                                                },
                input=self. input_list,

            )
            if response.status == "failed":
                    print(f"Response failed: {response.error}")

            for item in response.output:
                if item.type == "function_call":
                    function_name = item.name
                    result = None
                    if function_name=="search_policies":
                        result = search_policies(**json.loads(item.arguments))
                    
                    self.input_list.append(
                        FunctionCallOutput(
                            type="function_call_output",
                            output=result,
                            call_id=item.call_id,
                        )
                    )

            if self.input_list:
                response = self.openai_client.responses.create(
                    input=self.input_list,
                    previous_response_id=response.id,
                    extra_body={"agent_reference": {"name": self.agent.name, "type": "agent_reference"}},
                )
                # input_list.clear()
            return response.output_text

        # project_client.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
        # print("Deleted agent.")  
                            


                    
                
                

            

        