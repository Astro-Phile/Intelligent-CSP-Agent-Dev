from abc import ABC, abstractmethod

class BaseAgent(ABC):
    """Abstract Base Class for all CSP Agents."""
    def __init__(self, initial_state):
        pass
    
    @abstractmethod
    def get_next_move(self, visible_state):
        """Returns {'action': 'move', 'node': 'NODE_ID'}"""
        raise NotImplementedError("Agent must implement the move selection logic.")
    
    @abstractmethod
    def get_color_for_node(self, node_to_color, visible_state):
        """Returns {'action': 'color', 'node': 'NODE_ID', 'color': 'COLOR'}"""
        raise NotImplementedError("Agent must implement the color selection logic.")
