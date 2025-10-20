import json
import argparse
import importlib.util
import os
import glob
import sys 
import math # Import math for the score logic

# ====================================================================
# CRITICAL PATH SETUP: Must be at the very top to fix ModuleNotFoundError
# ====================================================================

# Calculate the project root (where 'core' and 'agents' directories live)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the project root to the system path to make 'core' and 'agents' modules discoverable
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# --- Now safe to import from 'core' and 'agents' ---
from core.game_engine import GraphColoringGame

# --- Global Configuration Constants ---
CONFIG_FILE = ".config.json"
AGENTS_DIR = "agents"
LEVELS_DIR = "levels"
RUNS_DIR = "runs" # New directory for log output

# ====================================================================
# CONFIGURATION PERSISTENCE FUNCTIONS
# ====================================================================

def get_config(available_agents):
    """Reads the configuration file or returns default if not found/invalid."""
    config_path = os.path.join(PROJECT_ROOT, CONFIG_FILE)
    
    default_agent = "CSPAgent" if "CSPAgent" in available_agents else available_agents[0] if available_agents else None
    
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            try:
                config = json.load(f)
                if config.get("last_agent") in available_agents:
                    return config
            except json.JSONDecodeError:
                pass
    
    return {"last_agent": default_agent}

def save_config(config):
    """Saves the current configuration state to the file."""
    config_path = os.path.join(PROJECT_ROOT, CONFIG_FILE)
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=4)

# ====================================================================
# AGENT LOADER & DISPLAY FUNCTIONS
# ====================================================================

def load_agent_class(agent_name):
    """Dynamically loads an agent class from the agents/ folder."""
    file_path = os.path.join(PROJECT_ROOT, AGENTS_DIR, f"{agent_name}.py")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Agent file not found: {file_path}")

    module_name = f"agent_module_{agent_name}"
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    
    spec.loader.exec_module(module)

    agent_class = getattr(module, agent_name, None)

    if agent_class is None:
        raise AttributeError(f"Class '{agent_name}' not found in {file_path}. Ensure the class name matches the file name.")

    return agent_class

def display_all_agent_details(available_agents, last_agent):
    """Prints a detailed menu showing all available agents and their purpose."""
    
    # Descriptions for the core agent types
    descriptions = {
        "CSPAgent": "Your primary, advanced CSP solver (MRV/LCV/AC-3/Retreat Plan).",
        "BaselineAgent": "Simple, greedy, non-heuristic agent (low benchmark).",
        "TemplateAgent": "Blank template. Fork and implement your own logic here!",
    }
    
    # --- CORRECT PATH FOR USER INSTRUCTIONS ---
    RUNNER_PATH = "core/runner.py" 
    
    print("\n" + "="*60)
    print("      🧠 Intelligent CSP Agent Development Showcase 🤖")
    print("="*60)
    print("Available Agent Implementations:")
    
    # Sort agents alphabetically for clean presentation
    for agent_name in sorted(available_agents):
        desc = descriptions.get(agent_name, "Custom/Community agent implementation.")
        indicator = " (LAST USED)" if agent_name == last_agent else ""
        print(f"  > {agent_name}{indicator}: {desc}")
        
    print("\n------------------------------------------------------------")
    print(f"COMMANDS:")
    print(f"  * Run default: python {RUNNER_PATH}")
    print(f"  * Run specific: python {RUNNER_PATH} [AGENT_NAME]")
    print(f"  * Show this menu: python {RUNNER_PATH} help")
    print("------------------------------------------------------------")

# ====================================================================
# GAME RUNNER (REFEREE) CLASS (MODIFIED FOR LOGGING)
# ====================================================================

class GameRunner:
    """The trusted "Referee" enforcing the Move-Then-Color turn cycle."""
    def __init__(self, level_file, agent_class, log_file):
        self.game = GraphColoringGame(level_file)
        self.agent = agent_class(self.game.get_visible_state())
        self.max_steps = len(self.game.nodes) * 10
        self.log_file = log_file 

    def _log(self, message):
        """Writes message to the dedicated log file."""
        self.log_file.write(message + '\n')
        self.game.log_step(message) # Also log internally for error handling

    def run_game(self):
        # Initial Log
        self._log(f"[LOG: Start] Starting level. Agent at: {self.game.current_node}")

        for step in range(self.max_steps):
            self._log(f"\n--- Step {step + 1} ---")
            
            # --- PHASE 1: GET MOVE DECISION ---
            self._log(f"[LOG: Move] Agent is at '{self.game.current_node}'. Requesting next move...")
            visible_state = self.game.get_visible_state()
            try:
                # The agent may print its chatter here. This output is suppressed
                # at the system level and captured in the log file via sys.stdout redirection 
                # (handled by the caller's environment, but written to the file here).
                move_action = self.agent.get_next_move(visible_state)
            except Exception as e:
                self._log(f"[LOG: CRASH] Agent crashed in get_next_move: {e}")
                return self._fail_game(f"Agent crashed in get_next_move: {e}")
            
            is_valid, message = self._validate_move(move_action, visible_state)
            if not is_valid:
                self._log(f"[LOG: INVALID] Invalid move action: {message}")
                return self._fail_game(f"Invalid move action: {message}")

            self.game.move_to(move_action['node'])
            
            # --- PHASE 2: FORCE COLOR DECISION ---
            self._log(f"[LOG: Color] Agent is now at '{self.game.current_node}'. Requesting color...")
            visible_state_after_move = self.game.get_visible_state()
            try:
                color_action = self.agent.get_color_for_node(self.game.current_node, visible_state_after_move)
            except Exception as e:
                self._log(f"[LOG: CRASH] Agent crashed in get_color_for_node: {e}")
                return self._fail_game(f"Agent crashed in get_color_for_node: {e}")

            is_valid, message = self._validate_color(color_action, visible_state_after_move)
            if not is_valid:
                self._log(f"[LOG: INVALID] Invalid color action: {message}")
                return self._fail_game(f"Invalid color action: {message}")

            self.game.assign_color(color_action['node'], color_action['color'])

            if self.game.is_fully_and_correctly_colored():
                self._log(f"\n[LOG: End] --- Puzzle Solved! ---")
                break
        
        if not self.game.is_fully_and_correctly_colored():
            self._log(f"[LOG: End] --- Max steps reached or puzzle incorrect. Game Over. ---")

        # Capture the final summary
        summary = self.game.get_final_summary()
        self._log(f"[LOG: Summary] Final Score: {summary['score']} (Correct: {summary['is_correct']}, Moves: {summary['moves']}, Reassignments: {summary['reassignments']})")
        
        return summary

    def _fail_game(self, error_message):
        """Handles a disqualification and returns a zero-score summary."""
        self._log(f"\n--- AGENT DISQUALIFIED ---")
        self._log(error_message)
        summary = self.game.get_final_summary()
        summary['score'] = 0
        summary['is_correct'] = False
        summary['error'] = error_message
        self._log(f"[LOG: Final Score] Score: {summary['score']} (Failed due to error or DQ)")
        return summary

    def _validate_move(self, action, state):
        """Validates a 'move' action."""
        if not isinstance(action, dict) or action.get('action') != 'move':
            return False, "Action must be a dictionary {'action': 'move', 'node': 'NODE_ID'}."
        node = action.get('node')
        if node not in state['visible_graph']['nodes']:
            return False, f"Cannot move to node '{node}' as it is not currently visible."
        return True, "OK"

    def _validate_color(self, action, state):
        """Validates a 'color' action."""
        if not isinstance(action, dict) or action.get('action') != 'color':
            return False, "Action must be a dictionary {'action': 'color', 'node': 'NODE_ID', 'color': 'COLOR'}."
        node = action.get('node')
        color = action.get('color')
        if node != state['current_node']:
            return False, f"Can only color the current node '{state['current_node']}', not '{node}'."
        if color not in state['available_colors']:
            return False, f"Color '{color}' is not valid for this level."
        return True, "OK"

# ====================================================================
# MULTI-LEVEL EXECUTION (Modified for Beautification)
# ====================================================================

def format_assignments_nicely(assignment_map):
    """Formats the final node coloring map into a clean, multi-line string."""
    if not assignment_map:
        return "No nodes were assigned colors."
    
    # Calculate column width based on longest node name
    if assignment_map:
        max_key_len = max(len(k) for k in assignment_map.keys())
    else:
        max_key_len = 5 # Default if map is empty
        
    line_format = f"  {{:<{max_key_len}}} : {{}}"
    
    output = ["\n--- Final Coloring Map ---"]
    
    # Sort by node name for consistent presentation
    for node, color in sorted(assignment_map.items()):
        output.append(line_format.format(node, color))
    
    output.append("--------------------------")
    return '\n'.join(output)

def run_all_levels(agent_class, agent_name):
    """Runs the specified agent across all levels in the levels/ directory."""
    levels_path = os.path.join(PROJECT_ROOT, LEVELS_DIR)
    runs_path = os.path.join(PROJECT_ROOT, RUNS_DIR)

    all_summaries = []
    total_score = 0
    
    # 1. Create the 'runs' directory if it doesn't exist
    if not os.path.exists(runs_path):
        os.makedirs(runs_path)
    
    level_files = glob.glob(os.path.join(levels_path, "*.json"))
    
    if not level_files:
        print(f"Error: No level files found in '{levels_path}'.")
        return

    print(f"\n--- Running Agent: {agent_name} on {len(level_files)} levels ---")
    
    for level_file in sorted(level_files):
        level_name = os.path.basename(level_file)
        log_file_name = f"{agent_name}_{level_name}_LOG.txt"
        log_full_path = os.path.join(runs_path, log_file_name)
        
        # Open the log file for writing for this level
        with open(log_full_path, 'w') as log_file:
            print(f"\n======== LEVEL: {level_name} ========")
            log_file.write(f"--- LEVEL START: {level_name} ---\n\n")
            
            # --- START OUTPUT REDIRECTION FOR AGENT CHATTER ---
            original_stdout = sys.stdout
            sys.stdout = log_file # Redirect all print() statements to the log file
            
            try:
                # Pass the log file handle to the GameRunner
                runner = GameRunner(level_file, agent_class, log_file)
                summary = runner.run_game()
                
                summary['level_file'] = level_name
                all_summaries.append(summary)
                
                level_score = summary.get('score', float('-inf'))
                is_correct = summary.get('is_correct')
                
                # --- END OUTPUT REDIRECTION AND RESTORE TERMINAL ---
                sys.stdout = original_stdout 
                
                # Terminal output for level summary (BEAUTIFIED)
                status_msg = "✅ SOLVED" if is_correct else "❌ FAILED"
                score_display = f"Score: {level_score}" if level_score != float('-inf') else "Score: N/A (Failed)"
                
                print(f"Status: {status_msg} | {score_display} | Log: {log_file_name}")
                print(format_assignments_nicely(summary['node_colors']))
                
                if level_score != float('-inf'):
                     total_score += level_score 
                
            except Exception as e:
                # Ensure terminal is restored on crash
                sys.stdout = original_stdout 
                print(f"CRITICAL ERROR running {level_name}: {e}")
                log_file.write(f"\n!!! EXCEPTION: {e} !!!\n")
                all_summaries.append({"level_file": level_name, "score": 0, "error": str(e)})

    print("\n" + "="*50)
    print(f"FINAL AGGREGATE SCORE for {agent_name}: {round(total_score, 2)}")
    print("="*50)

# ====================================================================
# MAIN ENTRY POINT
# ====================================================================

def main():
    # 1. Setup paths and find agents
    agents_path = os.path.join(PROJECT_ROOT, AGENTS_DIR)
    if not os.path.exists(agents_path):
        os.makedirs(agents_path)
    available_agents = [f.split('.')[0] for f in os.listdir(agents_path) if f.endswith('.py') and f != '__init__.py']
    
    # 2. Setup argparse (used only to grab the positional argument)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('agent_override', nargs='?', type=str)
    
    # Check if 'help' was explicitly requested anywhere in the argument list
    if 'help' in [arg.lower() for arg in sys.argv]:
        display_all_agent_details(available_agents, get_config(available_agents).get('last_agent'))
        sys.exit(0)

    # Parse args only to check for override value
    args, unknown = parser.parse_known_args()
    
    # 3. Load config and determine agent name
    config = get_config(available_agents)
    last_agent = config.get('last_agent')
    
    # 4. Show the menu and available options immediately
    display_all_agent_details(available_agents, last_agent)
    
    # 5. DETERMINE AGENT NAME
    agent_name = None
    
    if args.agent_override:
        if args.agent_override in available_agents:
            agent_name = args.agent_override
        else:
            print(f"\n--- ERROR: Agent '{args.agent_override}' not found. ---")
            sys.exit(1)
            
    elif last_agent and last_agent in available_agents:
        agent_name = last_agent
    else:
        print("\n--- EXECUTION HALTED: No valid default agent found. ---")
        sys.exit(1)
    
    print(f"\nExecuting default agent: {agent_name}...")

    # 6. Execute
    try:
        agent_class = load_agent_class(agent_name)
        run_all_levels(agent_class, agent_name)
        
        # --- PERSISTENCE: Save the successfully run agent name ---
        config['last_agent'] = agent_name
        save_config(config)
        
    except (FileNotFoundError, AttributeError, ValueError) as e:
        print(f"\n--- EXECUTION ERROR ---")
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected critical error occurred during execution: {e}")
        sys.exit(1)

# Call the main function when the script is run directly
if __name__ == "__main__":
    # Ensure levels directory exists before running
    levels_path = os.path.join(PROJECT_ROOT, LEVELS_DIR)
    if not os.path.exists(levels_path):
        os.makedirs(levels_path)
        
    main()