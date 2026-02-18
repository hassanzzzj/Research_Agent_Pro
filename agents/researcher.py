import os
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents.llm_agent import LlmAgent

def get_research_agent():
    llm = LiteLlm(model="groq/llama-3.3-70b-versatile")
    return LlmAgent(name="Research_Agent_Pro", model=llm)