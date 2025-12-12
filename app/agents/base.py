"""Base agent class for all AI agents in FinDocExtract."""

from pydantic_ai import Agent
from pydantic import BaseModel
from typing import Type, TypeVar, Optional
from app.core import settings, log_info, log_error

T = TypeVar('T', bound=BaseModel)


class BaseAgent:
    """
    Base class for all AI agents.
    
    Provides common functionality for agent initialization and execution
    using PydanticAI framework.
    """
    
    def __init__(self, system_prompt: str, model_name: Optional[str] = None):
        """
        Initialize the base agent.
        
        Args:
            agent_name: The name of the agent for logging and identification.
            system_prompt: The system prompt that defines agent behavior
            output_model: The Pydantic model class for the expected output.
        """
        self.agent_name = agent_name
        self.system_prompt = system_prompt
        self.output_model = output_model
        
        # Set OpenAI API key as environment variable for pydantic-ai
        if settings.openai_api_key:
            import os
            os.environ['OPENAI_API_KEY'] = settings.openai_api_key
        
        # Initialize PydanticAI agent
        self.agent = Agent(
            model=settings.agentic_model_name,
            result_type=output_model,
            system_prompt=system_prompt
        )
        
        log_info(
            f"Initialized {self.agent_name}",
            model=settings.agentic_model_name,
        )
    
    async def run(
        self,
        prompt: str,
        output_type: Type[T],
        deps: Optional[dict] = None,
    ) -> T:
        """
        Run the agent with the given prompt and return structured output.
        
        Args:
            prompt: The user prompt/question
            output_type: Pydantic model class for structured output
            deps: Optional dependencies to pass to the agent
            
        Returns:
            Structured output matching the output_type
        """
        try:
            log_info(
                f"Running {self.__class__.__name__}",
                prompt_length=len(prompt),
                output_type=output_type.__name__,
            )
            
            result = await self.agent.run(
                prompt,
                deps=deps or {},
            )
            
            return result
            
        except Exception as e:
            log_error(
                f"Error in {self.__class__.__name__}",
                error=str(e),
                prompt_preview=prompt[:100],
            )
            raise
    
    def update_system_prompt(self, new_prompt: str):
        """Update the system prompt for this agent."""
        self.system_prompt = new_prompt
        self.agent = Agent(
            self.model_name,
            system_prompt=self.system_prompt,
        )
        log_info(f"Updated system prompt for {self.__class__.__name__}")
