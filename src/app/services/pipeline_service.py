from agents import RunContextWrapper, Handoff
from config._agents.orchestrator_agent import OrchestratorAgent
from config.llm_configs.gemini_model import GeminiConfig
from config.settings import settings

class PipelineService:
    def __init__(self):
        self.orchestrator_agent = OrchestratorAgent(
            client=GeminiConfig().get_client(),
            agent_name="orchestrator",
            model_settings=GeminiConfig().create_model_settings()
        ).create_agent()