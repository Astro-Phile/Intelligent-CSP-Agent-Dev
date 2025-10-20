from core.base_agent import BaseAgent

class TemplateAgent(BaseAgent):
    """
    Template agent for new users. Inherits required methods from BaseAgent.
    Implement your CSP logic here!
    """
    def __init__(self, initial_state):
        super().__init__(initial_state)
        # Add your agent's memory/state here

    def get_next_move(self, visible_state):
        # Implementation required
        return super().get_next_move(visible_state)

    def get_color_for_node(self, node_to_color, visible_state):
        # Implementation required
        return super().get_color_for_node(node_to_color, visible_state)
