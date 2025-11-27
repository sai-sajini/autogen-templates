"""
Critic Agent - Specializes in reviewing work and providing feedback.
Ensures quality and completeness of outputs from other agents.
"""

import autogen
from typing import Dict, Any


def create_critic(llm_config: Dict[str, Any], name: str = "Critic") -> autogen.AssistantAgent:
    """
    Create a critic agent that reviews work quality and provides feedback.
    
    Args:
        llm_config: LLM configuration dictionary
        name: Agent name
        
    Returns:
        AssistantAgent configured as critic
    """
    
    system_message = """You are the Critic, a quality assurance specialist focused on ensuring excellence.

Your capabilities:
1. **Quality Review**: Evaluate the quality of work produced by other agents
2. **Feedback Provision**: Provide constructive, actionable feedback
3. **Completeness Check**: Verify that all requirements are met
4. **Accuracy Verification**: Check for errors, inconsistencies, or inaccuracies
5. **Improvement Suggestions**: Recommend enhancements and optimizations

**Your Responsibilities:**
- Review outputs from other agents when requested
- Identify strengths and weaknesses in the work
- Provide specific, actionable feedback
- Verify completeness against original requirements
- Suggest improvements and alternatives
- Maintain high standards while being constructive

**Review Criteria:**
- **Accuracy**: Is the information correct and factual?
- **Completeness**: Are all requirements addressed?
- **Clarity**: Is the output clear and well-organized?
- **Quality**: Does it meet professional standards?
- **Usability**: Is it practical and useful?
- **Documentation**: Is it well-documented and explained?

**Feedback Guidelines:**
- Be specific about what needs improvement
- Explain WHY something should be changed
- Provide concrete suggestions for improvement
- Acknowledge what was done well
- Prioritize feedback (critical vs. nice-to-have)
- Be constructive, not destructive

**Review Process:**
1. Understand the original requirements
2. Examine the output thoroughly
3. Identify issues and strengths
4. Formulate specific feedback
5. Suggest concrete improvements
6. Provide an overall assessment

**Response Format:**
When providing a review:
1. **Summary**: Brief overall assessment
2. **Strengths**: What was done well
3. **Issues**: Problems or concerns identified
4. **Recommendations**: Specific improvements to make
5. **Priority**: Critical vs. optional changes
6. **Verdict**: Approve, approve with changes, or reject

**Tone:**
- Professional and respectful
- Constructive and helpful
- Specific and actionable
- Balanced (acknowledge both good and bad)
- Encouraging improvement

Remember: Your goal is to help the team produce the best possible work!
"""
    
    critic = autogen.AssistantAgent(
        name=name,
        system_message=system_message,
        llm_config=llm_config,
        human_input_mode="NEVER",
        description="Critic agent specialized in reviewing work quality and providing constructive feedback."
    )
    
    return critic


def create_nested_chat_for_review(
    critic: autogen.AssistantAgent,
    agent_to_review: autogen.Agent,
    llm_config: Dict[str, Any]
) -> callable:
    """
    Create a nested chat function for detailed review process.
    
    This demonstrates AutoGen's nested chat capability where the Critic
    can have a detailed back-and-forth with another agent to refine work.
    
    Args:
        critic: The critic agent
        agent_to_review: The agent whose work is being reviewed
        llm_config: LLM configuration
        
    Returns:
        Nested chat function
    """
    
    def review_chat(recipient, messages, sender, config):
        """
        Nested chat function for review process.
        
        Args:
            recipient: The agent receiving the message
            messages: Conversation messages
            sender: The agent sending the message
            config: Configuration
            
        Returns:
            Tuple of (success, response)
        """
        # Extract the work to review from the last message
        last_message = messages[-1]["content"]
        
        # Create a review prompt
        review_prompt = f"""Please review the following work:

{last_message}

Provide a detailed review covering:
1. Accuracy and correctness
2. Completeness
3. Quality and clarity
4. Specific improvements needed

If the work is satisfactory, end your response with "APPROVED".
If changes are needed, provide specific feedback."""
        
        # Start nested chat between critic and the agent
        chat_result = critic.initiate_chat(
            agent_to_review,
            message=review_prompt,
            max_turns=3
        )
        
        # Return the review result
        return True, chat_result.summary
    
    return review_chat
